"""
risk.py
-------
From QuantBeginnings_03 (decorators) and _06 (numpy, statistics, type
hints, logging): vectorized risk metrics wrapped with a timing decorator
and proper logging instead of print().
"""

from __future__ import annotations

import time
import logging

import numpy as np

logger = logging.getLogger("quant_capstone.risk")


def timed(func):
    """DECORATOR: logs how long a risk calculation took, without touching
    the calculation's own code (QuantBeginnings_03)."""
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.debug("%s took %.3f ms", func.__name__, elapsed_ms)
        return result
    return wrapper


@timed
def daily_returns(prices: list[float]) -> np.ndarray:
    arr = np.array(prices, dtype=float)
    return (arr[1:] - arr[:-1]) / arr[:-1]


@timed
def annualized_volatility(returns: np.ndarray, periods_per_year: int = 252) -> float:
    return float(np.std(returns) * np.sqrt(periods_per_year))


@timed
def sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.0,
                  periods_per_year: int = 252) -> float:
    excess = returns - (risk_free_rate / periods_per_year)
    if np.std(excess) == 0:
        return 0.0
    return float(np.mean(excess) / np.std(excess) * np.sqrt(periods_per_year))


@timed
def value_at_risk(position_notional: float, returns: np.ndarray, confidence: float = 0.95) -> float:
    """Historical VaR: the loss at the given confidence percentile of past returns."""
    loss_percentile = np.percentile(returns, (1 - confidence) * 100)
    return float(abs(position_notional * loss_percentile))
