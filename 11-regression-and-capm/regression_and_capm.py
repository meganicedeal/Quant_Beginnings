"""
QUANT BEGINNINGS 11 - CORRELATION & LINEAR REGRESSION (CAPM BETA)
====================================================================
Continues from _09 (linear algebra) and _10 (distributions). This file
covers CORRELATION and LINEAR REGRESSION -- built from scratch using the
normal equations (pure linear algebra), then applied to a textbook quant
use case: estimating a stock's CAPM BETA by regressing its returns
against the market's returns.
"""

import numpy as np


# ---------------------------------------------------------------------------
# 1. COVARIANCE & CORRELATION (recap + formalize from _09)
# ---------------------------------------------------------------------------
def covariance(x: np.ndarray, y: np.ndarray) -> float:
    x_mean, y_mean = x.mean(), y.mean()
    return float(np.sum((x - x_mean) * (y - y_mean)) / (len(x) - 1))


def correlation(x: np.ndarray, y: np.ndarray) -> float:
    """
    Pearson correlation: covariance normalized to always sit in [-1, 1],
    so it's comparable across assets with very different volatilities.
    """
    return covariance(x, y) / (x.std(ddof=1) * y.std(ddof=1))


# ---------------------------------------------------------------------------
# 2. SIMPLE LINEAR REGRESSION FROM SCRATCH (normal equations)
# ---------------------------------------------------------------------------
def simple_linear_regression(x: np.ndarray, y: np.ndarray) -> tuple:
    """
    Fits y = alpha + beta * x by minimizing the sum of squared residuals.
    Derived directly from calculus (set derivatives of the error to zero)
    -- these are the classic closed-form OLS formulas, no library needed.
    """
    x_mean, y_mean = x.mean(), y.mean()
    beta = np.sum((x - x_mean) * (y - y_mean)) / np.sum((x - x_mean) ** 2)
    alpha = y_mean - beta * x_mean
    return alpha, beta


def r_squared(x: np.ndarray, y: np.ndarray, alpha: float, beta: float) -> float:
    """
    R^2: fraction of the variance in y "explained" by x. R^2 = 1 means a
    perfect linear fit; R^2 = 0 means the line explains nothing at all.
    """
    y_pred = alpha + beta * x
    ss_res = np.sum((y - y_pred) ** 2)       # unexplained variance
    ss_tot = np.sum((y - y.mean()) ** 2)     # total variance
    return 1 - (ss_res / ss_tot)


# ---------------------------------------------------------------------------
# 3. THE SAME REGRESSION, VIA PURE LINEAR ALGEBRA (matrix form)
# ---------------------------------------------------------------------------
def regression_via_matrix_algebra(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """
    OLS in matrix form: beta_hat = (X^T X)^-1 X^T y
    This is the SAME math as simple_linear_regression() above, but
    written the way it generalizes to MULTIPLE regression (many x
    columns -- multi-factor models) instead of just one.
    """
    X = np.column_stack([np.ones(len(x)), x])   # add an intercept column of 1s
    beta_hat = np.linalg.inv(X.T @ X) @ X.T @ y
    return beta_hat   # [alpha, beta]


# ---------------------------------------------------------------------------
# 4. APPLICATION: CAPM BETA ESTIMATION
# ---------------------------------------------------------------------------
def capm_beta_report(market_returns: np.ndarray, stock_returns: np.ndarray, ticker: str) -> None:
    """
    CAPM: stock_return = alpha + beta * market_return + noise.
    - beta > 1  -> stock amplifies market moves (more aggressive than the market)
    - beta < 1  -> stock dampens market moves (more defensive)
    - alpha     -> the stock's average return NOT explained by the market
                   (what active managers are really trying to find)
    """
    alpha, beta = simple_linear_regression(market_returns, stock_returns)
    r2 = r_squared(market_returns, stock_returns, alpha, beta)
    corr = correlation(market_returns, stock_returns)

    alpha_beta_matrix = regression_via_matrix_algebra(market_returns, stock_returns)

    print(f"\n--- CAPM regression for {ticker} vs the market ---")
    print(f"Correlation with market: {corr:.4f}")
    print(f"Alpha (closed-form): {alpha:.5f}, Beta (closed-form): {beta:.4f}")
    print(f"Alpha (matrix algebra): {alpha_beta_matrix[0]:.5f}, "
          f"Beta (matrix algebra): {alpha_beta_matrix[1]:.4f}")
    print(f"R^2: {r2:.4f} ({r2 * 100:.1f}% of {ticker}'s moves explained by the market)")

    if beta > 1.1:
        print(f"  -> {ticker} is MORE aggressive than the market.")
    elif beta < 0.9:
        print(f"  -> {ticker} is MORE defensive than the market.")
    else:
        print(f"  -> {ticker} roughly tracks the market.")


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_11: Correlation & Linear Regression (CAPM Beta) ===")

    rng = np.random.default_rng(42)
    n_days = 250

    # Simulated market returns: small drift, realistic daily vol
    market_returns = rng.normal(0.0004, 0.01, n_days)

    # An "aggressive" stock: beta ~1.5, plus some idiosyncratic noise + tiny alpha
    aggressive_stock = 0.0002 + 1.5 * market_returns + rng.normal(0, 0.008, n_days)

    # A "defensive" stock: beta ~0.6, low idiosyncratic noise
    defensive_stock = 0.0001 + 0.6 * market_returns + rng.normal(0, 0.004, n_days)

    capm_beta_report(market_returns, aggressive_stock, "AGGR")
    capm_beta_report(market_returns, defensive_stock, "DEFN")

    # cross-check against numpy's own polyfit / corrcoef to prove correctness
    np_beta, np_alpha = np.polyfit(market_returns, aggressive_stock, deg=1)
    np_corr = np.corrcoef(market_returns, aggressive_stock)[0, 1]
    print(f"\n(numpy cross-check for AGGR) alpha={np_alpha:.5f}, "
          f"beta={np_beta:.4f}, corr={np_corr:.4f}")


if __name__ == "__main__":
    run_demo()
