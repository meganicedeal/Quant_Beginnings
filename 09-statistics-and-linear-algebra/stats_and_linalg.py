"""
QUANT BEGINNINGS 09 - DESCRIPTIVE STATISTICS & LINEAR ALGEBRA BASICS
=======================================================================
Continues from _08 (probability) into the two toolkits every quant uses
constantly: DESCRIPTIVE STATISTICS (summarizing a data set with a few
numbers) and LINEAR ALGEBRA (vectors, matrices, covariance) -- both
demonstrated on a small multi-asset portfolio, since "returns as a
vector" and "risk as a matrix" is exactly how real portfolio math works.
"""

import numpy as np


# ---------------------------------------------------------------------------
# 1. DESCRIPTIVE STATISTICS (built manually first, then cross-checked)
# ---------------------------------------------------------------------------
def mean(data: list) -> float:
    return sum(data) / len(data)


def median(data: list) -> float:
    ordered = sorted(data)
    n = len(ordered)
    mid = n // 2
    if n % 2 == 0:
        return (ordered[mid - 1] + ordered[mid]) / 2
    return ordered[mid]


def variance(data: list, sample: bool = True) -> float:
    """Sample variance divides by (n-1) (Bessel's correction); population by n."""
    m = mean(data)
    squared_diffs = [(x - m) ** 2 for x in data]
    denom = len(data) - 1 if sample else len(data)
    return sum(squared_diffs) / denom


def std_dev(data: list, sample: bool = True) -> float:
    return variance(data, sample) ** 0.5


def skewness(data: list) -> float:
    """
    Measures asymmetry: positive skew = long right tail (occasional huge
    gains), negative skew = long left tail (occasional huge losses --
    the scary one for risk managers).
    """
    m, s, n = mean(data), std_dev(data, sample=False), len(data)
    return sum(((x - m) / s) ** 3 for x in data) / n


def kurtosis(data: list) -> float:
    """
    Measures tail 'fatness' relative to a normal distribution (excess
    kurtosis, so a normal distribution scores 0). Fat tails = more
    extreme moves than a normal model would predict -- very relevant
    for financial returns, which are famously fat-tailed.
    """
    m, s, n = mean(data), std_dev(data, sample=False), len(data)
    return sum(((x - m) / s) ** 4 for x in data) / n - 3


def percentile(data: list, p: float) -> float:
    """p in [0, 100]. Uses linear interpolation, same idea as np.percentile."""
    ordered = sorted(data)
    k = (len(ordered) - 1) * (p / 100)
    f, c = int(k), min(int(k) + 1, len(ordered) - 1)
    if f == c:
        return ordered[f]
    return ordered[f] + (ordered[c] - ordered[f]) * (k - f)


# ---------------------------------------------------------------------------
# 2. VECTORS
# ---------------------------------------------------------------------------
def dot_product(v1: np.ndarray, v2: np.ndarray) -> float:
    """
    v1 . v2 -- used everywhere in quant: portfolio return = weights . returns.
    """
    return float(np.dot(v1, v2))


def vector_norm(v: np.ndarray) -> float:
    """Euclidean length of a vector -- e.g. the 'size' of a risk exposure."""
    return float(np.linalg.norm(v))


# ---------------------------------------------------------------------------
# 3. MATRICES
# ---------------------------------------------------------------------------
def matrix_multiply(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return a @ b   # the @ operator IS matrix multiplication in Python


def transpose(a: np.ndarray) -> np.ndarray:
    return a.T


def matrix_inverse(a: np.ndarray) -> np.ndarray:
    """Needed constantly for portfolio optimization (inverting a covariance matrix)."""
    return np.linalg.inv(a)


# ---------------------------------------------------------------------------
# 4. COVARIANCE & CORRELATION MATRICES FOR A PORTFOLIO
# ---------------------------------------------------------------------------
def covariance_matrix(returns_by_asset: dict) -> tuple:
    """
    Stacks each asset's return series into a matrix and computes the
    covariance matrix -- the single most important object in portfolio
    theory: it tells you how assets move TOGETHER, not just individually.
    """
    tickers = list(returns_by_asset.keys())
    matrix = np.vstack([returns_by_asset[t] for t in tickers])
    cov = np.cov(matrix)
    return tickers, cov


def portfolio_variance(weights: np.ndarray, cov: np.ndarray) -> float:
    """
    Portfolio variance = w^T * Cov * w  -- a single matrix expression that
    captures every asset's risk AND every pairwise correlation at once.
    """
    return float(weights.T @ cov @ weights)


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_09: Descriptive Statistics & Linear Algebra ===\n")

    jsq_returns = [0.012, -0.008, 0.021, -0.030, 0.045, 0.002, -0.015]

    print("--- Descriptive statistics on JSQ daily returns ---")
    print(f"Mean:     {mean(jsq_returns):.5f}")
    print(f"Median:   {median(jsq_returns):.5f}")
    print(f"Std dev:  {std_dev(jsq_returns):.5f}")
    print(f"Skewness: {skewness(jsq_returns):.4f}")
    print(f"Kurtosis: {kurtosis(jsq_returns):.4f} (excess)")
    print(f"95th percentile: {percentile(jsq_returns, 95):.5f}")

    # cross-check against numpy to prove the manual formulas are correct
    print(f"\n(numpy cross-check) mean={np.mean(jsq_returns):.5f}, "
          f"std={np.std(jsq_returns, ddof=1):.5f}")

    print("\n--- Vectors: portfolio return as a dot product ---")
    weights = np.array([0.4, 0.35, 0.25])
    asset_returns = np.array([0.02, -0.01, 0.015])
    port_return = dot_product(weights, asset_returns)
    print(f"Weights: {weights}, Returns: {asset_returns}")
    print(f"Portfolio return (w . r): {port_return:.5f}")
    print(f"Norm of weight vector: {vector_norm(weights):.5f}")

    print("\n--- Matrices: covariance & portfolio variance ---")
    returns_by_asset = {
        "JSQ": np.array(jsq_returns),
        "DRW": np.array([0.005, -0.002, 0.018, -0.021, 0.030, 0.001, -0.009]),
        "HRT": np.array([-0.003, 0.010, 0.005, -0.015, 0.022, -0.004, 0.008]),
    }
    tickers, cov = covariance_matrix(returns_by_asset)
    print(f"Tickers: {tickers}")
    print(f"Covariance matrix:\n{np.round(cov, 6)}")

    port_var = portfolio_variance(weights, cov)
    print(f"\nPortfolio variance (w^T . Cov . w): {port_var:.6f}")
    print(f"Portfolio volatility: {port_var ** 0.5:.6f}")

    print("\n--- Matrix inverse (used later for optimal weight solving) ---")
    inv_cov = matrix_inverse(cov)
    identity_check = np.round(cov @ inv_cov, 6)
    print(f"Cov @ Cov_inverse (should be identity):\n{identity_check}")


if __name__ == "__main__":
    run_demo()
