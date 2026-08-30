"""
statistics.py
--------------
Recap + reuse of QuantBeginnings_09 (descriptive stats) and _11
(correlation & regression), applied to CAPM beta estimation.
"""

import numpy as np


def descriptive_stats(returns: np.ndarray) -> dict:
    return {
        "mean": float(np.mean(returns)),
        "std": float(np.std(returns, ddof=1)),
        "skew": float(_skewness(returns)),
        "kurtosis": float(_kurtosis(returns)),
    }


def _skewness(data: np.ndarray) -> float:
    m, s, n = data.mean(), data.std(ddof=0), len(data)
    return np.sum(((data - m) / s) ** 3) / n


def _kurtosis(data: np.ndarray) -> float:
    m, s, n = data.mean(), data.std(ddof=0), len(data)
    return np.sum(((data - m) / s) ** 4) / n - 3


def correlation(x: np.ndarray, y: np.ndarray) -> float:
    return float(np.corrcoef(x, y)[0, 1])


def capm_beta(market_returns: np.ndarray, stock_returns: np.ndarray) -> tuple:
    """Returns (alpha, beta, r_squared) from an OLS regression of
    stock returns on market returns (QuantBeginnings_11)."""
    x_mean, y_mean = market_returns.mean(), stock_returns.mean()
    beta = np.sum((market_returns - x_mean) * (stock_returns - y_mean)) \
        / np.sum((market_returns - x_mean) ** 2)
    alpha = y_mean - beta * x_mean

    y_pred = alpha + beta * market_returns
    ss_res = np.sum((stock_returns - y_pred) ** 2)
    ss_tot = np.sum((stock_returns - y_mean) ** 2)
    r_squared = 1 - ss_res / ss_tot

    return float(alpha), float(beta), float(r_squared)
