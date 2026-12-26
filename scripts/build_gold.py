"""Build the gold feature table from silver.

Run from the project root:
    uv run python scripts/build_gold.py
"""

import logging

from demand_forecast.features.build_features import build_features
from demand_forecast.utils.config import load_config, resolve_path
from demand_forecast.utils.spark import get_spark

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    logging.getLogger("py4j").setLevel(logging.WARNING)

    config = load_config()
    paths = config["paths"]
    spark = get_spark("build-gold")
    try:
        build_features(
            spark,
            resolve_path(paths["silver"]),
            resolve_path(paths["gold"]),
            horizon=config["features"]["horizon"],
            start_date=config["features"]["start_date"],
        )
    finally:
        spark.stop()
    logger.info("Gold layer built.")


if __name__ == "__main__":
    main()
