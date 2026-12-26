"""Build the gold layer: model features for every store, item and day."""

import logging
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window, WindowSpec

logger = logging.getLogger(__name__)

EXTRA_LAGS = [0, 7, 14]
ROLLING_WINDOWS = [7, 28, 56]


def item_window() -> WindowSpec:
    """Group rows by item, so each item only sees its own history."""
    return Window.partitionBy("item_id")


def add_calendar_features(df: DataFrame) -> DataFrame:
    """Add features that are known in advance from the date."""
    return (
        df.withColumn("day_of_week", F.weekday("calendar_date") + 1)
        .withColumn("day_of_month", F.dayofmonth("calendar_date"))
        .withColumn("month", F.month("calendar_date"))
        .withColumn(
            "days_since_launch", F.col("day_num") - F.min("day_num").over(item_window())
        )
        .withColumn("is_closed", (F.col("month") == 12) & (F.col("day_of_month") == 25))
    )


def add_sales_history(df: DataFrame, horizon: int) -> DataFrame:
    """Add past sales, using only days at least `horizon` days old."""
    by_day = item_window().orderBy("day_num")

    # Closed days are not real demand, so they are left out of the history.
    df = df.withColumn("demand", F.when(~F.col("is_closed"), F.col("units_sold")))

    for extra in EXTRA_LAGS:
        lag = horizon + extra
        df = df.withColumn(f"lag_{lag}", F.lag("demand", lag).over(by_day))

    for days in ROLLING_WINDOWS:
        past_days = by_day.rowsBetween(-(horizon + days - 1), -horizon)
        df = df.withColumn(f"mean_{days}d", F.avg("demand").over(past_days))

    last_28 = by_day.rowsBetween(-(horizon + 27), -horizon)
    is_zero = F.when(F.col("demand") == 0, 1).when(F.col("demand") > 0, 0)
    return df.withColumn("zero_share_28d", F.avg(is_zero).over(last_28)).drop("demand")


def add_price_features(df: DataFrame) -> DataFrame:
    """Compare today's price with the item's average price so far."""
    so_far = item_window().orderBy("day_num").rowsBetween(Window.unboundedPreceding, 0)
    return df.withColumn(
        "price_vs_avg", F.col("sell_price") / F.avg("sell_price").over(so_far)
    )


def build_store_features(
    store_sales: DataFrame, horizon: int, start_date: str
) -> DataFrame:
    """Build all features for one store."""
    df = add_calendar_features(store_sales)
    df = add_sales_history(df, horizon)
    df = add_price_features(df)

    history_cols = [f"lag_{horizon + e}" for e in EXTRA_LAGS]
    history_cols += [f"mean_{d}d" for d in ROLLING_WINDOWS]
    history_cols += ["zero_share_28d"]

    return df.filter(F.col("calendar_date") >= start_date).select(
        "item_id",
        "dept_id",
        "cat_id",
        "state_id",
        "day_num",
        "calendar_date",
        "units_sold",
        "is_closed",
        F.col("day_of_week").cast("tinyint").alias("day_of_week"),
        F.col("day_of_month").cast("tinyint").alias("day_of_month"),
        F.col("month").cast("tinyint").alias("month"),
        "days_since_launch",
        "is_snap_day",
        "event_type_1",
        F.col("sell_price").cast("float").alias("sell_price"),
        F.col("price_vs_avg").cast("float").alias("price_vs_avg"),
        *[F.col(c).cast("float").alias(c) for c in history_cols],
    )


def build_features(
    spark: SparkSession, silver_dir: Path, gold_dir: Path, horizon: int, start_date: str
) -> None:
    """Build the gold features table, one store at a time."""
    sales = spark.read.parquet(str(silver_dir / "sales_daily"))
    stores = sorted(
        row.store_id for row in sales.select("store_id").distinct().collect()
    )

    for store_id in stores:
        features = build_store_features(
            sales.filter(F.col("store_id") == store_id), horizon, start_date
        )
        out_path = gold_dir / "features" / f"store_id={store_id}"
        features.write.mode("overwrite").parquet(str(out_path))
        logger.info("Wrote %s", out_path)
