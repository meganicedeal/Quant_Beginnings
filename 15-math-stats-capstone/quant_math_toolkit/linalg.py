"""
linalg.py
---------
Recap + extension of QuantBeginnings_09's vectors/matrices/covariance,
now used for real MARKOWITZ MEAN-VARIANCE PORTFOLIO OPTIMIZATION -- the
foundational result of modern portfolio theory, solved here with pure
matrix algebra (matrix inversion), no external optimizer library needed.
"""

import numpy as np


def covariance_matrix(returns_matrix: np.ndarray) -> np.ndarray:
    """returns_matrix: shape (num_assets, num_observations)."""
    return np.cov(returns_matrix)


def min_variance_portfolio(cov: np.ndarray) -> np.ndarray:
    """
    The GLOBAL MINIMUM VARIANCE portfolio: the weights that minimize
    portfolio variance subject only to "weights sum to 1" (no return
    target). Closed form via Lagrange multipliers:
        w = (Cov^-1 . 1) / (1^T . Cov^-1 . 1)
    """
    n = cov.shape[0]
    ones = np.ones(n)
    inv_cov = np.linalg.inv(cov)
    numerator = inv_cov @ ones
    denominator = ones @ inv_cov @ ones
    return numerator / denominator


def tangency_portfolio(cov: np.ndarray, expected_returns: np.ndarray, risk_free_rate: float) -> np.ndarray:
    """
    The TANGENCY (maximum Sharpe ratio) portfolio: the single risky
    portfolio that, combined with the risk-free asset, gives the best
    possible risk-adjusted return for ANY investor, regardless of risk
    tolerance -- the "two-fund separation" result from portfolio theory.
    Closed form:
        w = (Cov^-1 . excess_returns) / (1^T . Cov^-1 . excess_returns)
    """
    excess_returns = expected_returns - risk_free_rate
    inv_cov = np.linalg.inv(cov)
    ones = np.ones(cov.shape[0])
    numerator = inv_cov @ excess_returns
    denominator = ones @ inv_cov @ excess_returns
    return numerator / denominator


def portfolio_stats(weights: np.ndarray, expected_returns: np.ndarray, cov: np.ndarray) -> dict:
    port_return = float(weights @ expected_returns)
    port_variance = float(weights @ cov @ weights)
    port_vol = port_variance ** 0.5
    return {"return": port_return, "volatility": port_vol, "variance": port_variance}
