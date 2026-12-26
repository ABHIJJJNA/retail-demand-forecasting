"""Score two simple forecasts that our model has to beat.

Run from the project root:
    uv run python scripts/run_baselines.py
"""

import logging

import duckdb
import pandas as pd

from demand_forecast.models.backtest import make_folds
from demand_forecast.models.metrics import bias, wape
from demand_forecast.utils.config import load_config, resolve_path

logger = logging.getLogger(__name__)

BASELINES = {"same day 4 weeks ago": "lag_28", "28-day average": "mean_28d"}


def score(df: pd.DataFrame) -> dict[str, float]:
    """Score every baseline on one group of rows."""
    scores = {}
    for name, column in BASELINES.items():
        scores[f"{name} | WAPE"] = wape(df["units_sold"], df[column])
        scores[f"{name} | bias"] = bias(df["units_sold"], df[column])
    return scores


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    config = load_config()
    gold = resolve_path(config["paths"]["gold"])
    folds = make_folds(
        last_day=config["backtest"]["last_day"],
        horizon=config["features"]["horizon"],
        n_folds=config["backtest"]["n_folds"],
    )

    con = duckdb.connect()
    con.execute("SET memory_limit = '2GB'")
    by_fold, tests = {}, []
    for fold in folds:
        test = con.execute(
            f"""
            SELECT cat_id, units_sold, lag_28, mean_28d
            FROM read_parquet('{gold}/features/*/*.parquet', hive_partitioning = true)
            WHERE day_num BETWEEN ? AND ? AND NOT is_closed
            """,
            [fold.test_start, fold.test_end],
        ).df()
        # Products launched under 28 days earlier have no history yet, so we guess 0.
        n_missing = int(test["mean_28d"].isna().sum())
        logger.info("%s: %s rows, %s without history", fold, len(test), n_missing)
        test = test.fillna({"lag_28": 0, "mean_28d": 0})
        by_fold[fold.name] = score(test)
        tests.append(test)

    all_tests = pd.concat(tests)
    by_category = {cat: score(group) for cat, group in all_tests.groupby("cat_id")}
    by_category["ALL"] = score(all_tests)

    print("\nBy fold (%)\n", pd.DataFrame(by_fold).round(1), sep="")
    print("\nBy category, all folds (%)\n", pd.DataFrame(by_category).round(1), sep="")


if __name__ == "__main__":
    main()
