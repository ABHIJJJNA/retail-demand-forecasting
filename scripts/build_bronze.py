"""Build the bronze layer from the raw M5 CSV files.

Run with:
    uv run python scripts/build_bronze.py
"""

import logging

import pyarrow.dataset as ds

from demand_forecast.data.bronze import build_calendar, build_sales, build_sell_prices
from demand_forecast.utils.config import load_config, resolve_path

# Expected row counts from the raw CSVs (checked with `wc -l`, minus the header line).
EXPECTED_ROWS = {
    "calendar": 1_969,
    "sell_prices": 6_841_121,
    "sales_wide": 30_490,
}

logger = logging.getLogger(__name__)


def validate(bronze_dir) -> None:
    """Check that every bronze table has exactly the expected number of rows."""
    for table, expected in EXPECTED_ROWS.items():
        dataset = ds.dataset(bronze_dir / table, format="parquet", partitioning="hive")
        actual = dataset.count_rows()
        assert actual == expected, (
            f"{table}: expected {expected} rows, got {actual}"
        )  # This must be true. If not, crash with this message
        logger.info("check passed: %s has %d rows", table, actual)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    config = load_config()
    raw_dir = resolve_path(config["paths"]["raw"])
    bronze_dir = resolve_path(config["paths"]["bronze"])

    build_calendar(raw_dir, bronze_dir)
    build_sell_prices(raw_dir, bronze_dir)
    build_sales(raw_dir, bronze_dir)

    validate(bronze_dir)
    logger.info("Bronze layer built successfully.")


if __name__ == "__main__":
    main()
