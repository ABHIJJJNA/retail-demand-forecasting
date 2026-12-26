"""Tests for the error measures, using numbers small enough to check by hand."""

import pytest

from demand_forecast.models.metrics import bias, wape


def test_perfect_forecast_has_no_error():
    assert wape([5, 10], [5, 10]) == 0
    assert bias([5, 10], [5, 10]) == 0


def test_wape_adds_up_misses_in_both_directions():
    # Misses of 2 and 2 on total sales of 20.
    assert wape([10, 10], [8, 12]) == pytest.approx(20)


def test_bias_lets_opposite_misses_cancel_out():
    assert bias([10, 10], [8, 12]) == pytest.approx(0)


def test_bias_is_negative_when_forecasting_too_low():
    assert bias([10, 10], [8, 8]) == pytest.approx(-20)
