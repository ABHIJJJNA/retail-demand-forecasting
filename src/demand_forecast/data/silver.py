"""Build the silver layer: one clean row per store, item and day."""

import logging
from pathlib import Path

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

logger = logging.getLogger(__name__)

ID_COLS = ["item_id", "dept_id", "cat_id", "state_id"]


def load_calendar(spark: SparkSession, bronze_dir: Path) -> DataFrame:
    """Load the calendar with a numeric day and matching week type."""
    return spark.read.parquet(str(bronze_dir / "calendar")).select(
        F.expr("CAST(substring(d, 3) AS INT)").alias("day_num"),
        "calendar_date",
        F.col("wm_yr_wk").cast("int").alias("wm_yr_wk"),
        "event_name_1",
        "event_type_1",
        "snap_ca",
        "snap_tx",
        "snap_wi",
    )


def reshape_to_long(store_wide: DataFrame) -> DataFrame:
    """Turn one column per day into one row per day."""
    day_cols = sorted(
        [c for c in store_wide.columns if c.startswith("d_")],
        key=lambda c: int(c[2:]),
    )
    return store_wide.select(
        *ID_COLS,
        F.posexplode(F.array(*day_cols)).alias("day_idx", "units_sold"),
    ).select(
        *ID_COLS,
        (F.col("day_idx") + 1).alias("day_num"),
        "units_sold",
    )


def build_store(
    store_wide: DataFrame, store_prices: DataFrame, calendar: DataFrame
) -> DataFrame:
    """Build the silver rows for a single store."""
    launch = store_prices.groupBy("item_id").agg(F.min("wm_yr_wk").alias("launch_week"))
    prices = store_prices.select("item_id", "wm_yr_wk", "sell_price")

    snap = (
        F.when(F.col("state_id") == "CA", F.col("snap_ca"))
        .when(F.col("state_id") == "TX", F.col("snap_tx"))
        .when(F.col("state_id") == "WI", F.col("snap_wi"))
    )

    return (
        reshape_to_long(store_wide)
        .join(F.broadcast(calendar), on="day_num", how="inner")
        .join(F.broadcast(launch), on="item_id", how="inner")
        .filter(F.col("wm_yr_wk") >= F.col("launch_week"))
        .join(F.broadcast(prices), on=["item_id", "wm_yr_wk"], how="left")
        .withColumn("is_snap_day", snap)
        .select(
            *ID_COLS,
            "day_num",
            "calendar_date",
            "wm_yr_wk",
            "launch_week",
            "units_sold",
            "sell_price",
            "is_snap_day",
            "event_name_1",
            "event_type_1",
        )
    )


def build_sales_daily(spark: SparkSession, bronze_dir: Path, silver_dir: Path) -> None:
    """Build the silver sales table, one store at a time to limit memory use."""
    sales_wide = spark.read.parquet(str(bronze_dir / "sales_wide"))
    sell_prices = spark.read.parquet(str(bronze_dir / "sell_prices"))
    calendar = load_calendar(spark, bronze_dir)

    stores = sorted(
        row.store_id for row in sales_wide.select("store_id").distinct().collect()
    )

    for store_id in stores:
        is_store = F.col("store_id") == store_id
        store_daily = build_store(
            sales_wide.filter(is_store),
            sell_prices.filter(is_store),
            calendar,
        )
        out_path = silver_dir / "sales_daily" / f"store_id={store_id}"
        store_daily.write.mode("overwrite").parquet(str(out_path))
        logger.info("Wrote %s", out_path)
