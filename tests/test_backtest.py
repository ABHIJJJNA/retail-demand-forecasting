"""Tests for the time-based splits."""

from demand_forecast.models.backtest import make_folds

FOLDS = make_folds(last_day=1941, horizon=28, n_folds=3)


def test_training_always_ends_before_testing_starts():
    for fold in FOLDS:
        assert fold.train_end < fold.test_start


def test_each_test_period_has_28_days():
    for fold in FOLDS:
        assert fold.test_end - fold.test_start + 1 == 28


def test_test_periods_are_back_to_back_and_end_on_the_last_day():
    assert FOLDS[0].test_end + 1 == FOLDS[1].test_start
    assert FOLDS[1].test_end + 1 == FOLDS[2].test_start
    assert FOLDS[2].test_end == 1941
