"""Split the data by time, so forecasts are always tested on later days."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Fold:
    """One backtest round: train up to one day, test on the days after it."""

    name: str
    train_end: int
    test_start: int
    test_end: int


def make_folds(last_day: int, horizon: int, n_folds: int) -> list[Fold]:
    """Create back-to-back test periods, oldest first, ending on last_day."""
    folds = []
    for i in range(n_folds):
        test_end = last_day - (n_folds - 1 - i) * horizon
        test_start = test_end - horizon + 1
        folds.append(
            Fold(
                name=f"fold_{i + 1}",
                train_end=test_start - 1,
                test_start=test_start,
                test_end=test_end,
            )
        )
    return folds
