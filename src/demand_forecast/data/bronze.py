"""Convert raw M5 CSV files into the bronze layer (typed, partitioned Parquet)."""

import logging
import shutil
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)


def _reset_dir(path: Path) -> None:
    """Delete a folder if it exists, then recreate it empty. Makes reruns safe."""
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def build_calendar(raw_dir: Path, bronze_dir: Path) -> None:
    """Clean calendar.csv and save it as a single Parquet file."""
    df = pd.read_csv(raw_dir / "calendar.csv")

    df.columns = df.columns.str.lower()
    df = df.rename(columns={"date": "calendar_date"})
    df["calendar_date"] = pd.to_datetime(df["calendar_date"]).dt.date

    for col in ["snap_ca", "snap_tx", "snap_wi"]:
        df[col] = df[col].astype("int8")

    out_dir = bronze_dir / "calendar"
    _reset_dir(out_dir)
    df.to_parquet(out_dir / "calendar.parquet", index=False)
    logger.info("calendar: wrote %d rows to %s", len(df), out_dir)


def build_sell_prices(raw_dir: Path, bronze_dir: Path) -> None:
    """Convert sell_prices.csv to Parquet, partitioned by store_id."""
    df = pd.read_csv(
        raw_dir / "sell_prices.csv",
        dtype={
            "store_id": "string",
            "item_id": "string",
            "wm_yr_wk": "int32",
            "sell_price": "float64",
        },
    )

    out_dir = bronze_dir / "sell_prices"
    _reset_dir(out_dir)
    df.to_parquet(out_dir, partition_cols=["store_id"], index=False)
    logger.info("sell_prices: wrote %d rows to %s", len(df), out_dir)


def build_sales(raw_dir: Path, bronze_dir: Path) -> None:
    """Convert the wide sales file to Parquet, partitioned by store_id."""
    path = raw_dir / "sales_train_evaluation.csv"

    header = pd.read_csv(path, nrows=0).columns
    day_cols = [col for col in header if col.startswith("d_")]
    dtypes = {col: "int16" for col in day_cols}

    df = pd.read_csv(path, dtype=dtypes)

    out_dir = bronze_dir / "sales_wide"
    _reset_dir(out_dir)
    df.to_parquet(out_dir, partition_cols=["store_id"], index=False)
    logger.info(
        "sales_wide: wrote %d rows x %d day columns to %s",
        len(df),
        len(day_cols),
        out_dir,
    )
