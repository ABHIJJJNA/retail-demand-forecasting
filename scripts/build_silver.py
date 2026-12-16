"""Build the silver layer from bronze.

Run from the project root:
    uv run python scripts/build_silver.py
"""

import logging

from demand_forecast.data.silver import build_sales_daily
from demand_forecast.utils.config import load_config, resolve_path
from demand_forecast.utils.spark import get_spark

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    # py4j connects Python to Spark and logs a lot of detail we don't need.
    logging.getLogger("py4j").setLevel(logging.WARNING)

    paths = load_config()["paths"]
    spark = get_spark("build-silver")
    try:
        build_sales_daily(
            spark, resolve_path(paths["bronze"]), resolve_path(paths["silver"])
        )
    finally:
        spark.stop()
    logger.info("Silver layer built.")


if __name__ == "__main__":
    main()
