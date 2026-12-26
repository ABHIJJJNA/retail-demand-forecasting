"""Error measures for demand forecasts."""

import numpy as np


def wape(actual: np.ndarray, forecast: np.ndarray) -> float:
    """Return the total absolute error as a percentage of total sales."""
    actual, forecast = (
        np.asarray(actual, dtype=float),
        np.asarray(forecast, dtype=float),
    )
    return float(100 * np.abs(actual - forecast).sum() / actual.sum())


def bias(actual: np.ndarray, forecast: np.ndarray) -> float:
    """Return over-forecasting (+) or under-forecasting (-) as a percentage of sales."""
    actual, forecast = (
        np.asarray(actual, dtype=float),
        np.asarray(forecast, dtype=float),
    )
    return float(100 * (forecast - actual).sum() / actual.sum())
