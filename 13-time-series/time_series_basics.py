"""
QUANT BEGINNINGS 13 - TIME SERIES BASICS
===========================================
Continues from _12 (calculus/optimization). Prices aren't just random
numbers -- they arrive in ORDER, over TIME, and that order matters. This
file covers: the RANDOM WALK model, AUTOCORRELATION, an intuitive check
for STATIONARITY, MOVING AVERAGES (SMA/EMA), and a simple AR(1) model --
the building blocks behind almost every "does the past predict the
future?" question in quant research.
"""

import numpy as np


# ---------------------------------------------------------------------------
# 1. THE RANDOM WALK
# ---------------------------------------------------------------------------
def simulate_random_walk(num_steps: int, step_std: float = 1.0, seed: int = 1) -> np.ndarray:
    """
    A random walk: each step is an independent random increment added to
    the previous value. The classic (weak-form efficient market) null
    hypothesis for stock prices: "tomorrow's price = today's price + noise,
    with NO predictable pattern in the noise."
    """
    rng = np.random.default_rng(seed)
    steps = rng.normal(0, step_std, num_steps)
    return np.cumsum(steps)   # cumulative sum -> the walk itself


# ---------------------------------------------------------------------------
# 2. STATIONARITY (intuitive check, not a formal statistical test)
# ---------------------------------------------------------------------------
def rolling_mean_std(series: np.ndarray, window: int) -> tuple:
    """
    A STATIONARY series has roughly constant mean/variance over time. A
    quick, intuitive way to SEE non-stationarity: compute the mean and
    std over a rolling window and watch whether they drift. A random
    walk's rolling mean drifts all over the place (non-stationary); its
    STEP SIZES (the differences) do not (stationary).
    """
    means = np.array([series[i:i + window].mean() for i in range(len(series) - window)])
    stds = np.array([series[i:i + window].std() for i in range(len(series) - window)])
    return means, stds


# ---------------------------------------------------------------------------
# 3. AUTOCORRELATION FUNCTION (ACF)
# ---------------------------------------------------------------------------
def autocorrelation(series: np.ndarray, lag: int) -> float:
    """
    Correlation of a series with a LAGGED copy of itself. If lag-1
    autocorrelation is near zero, today's move tells you nothing about
    tomorrow's move (consistent with efficient markets). A meaningfully
    nonzero autocorrelation is exactly the kind of pattern a trend or
    mean-reversion strategy tries to exploit.
    """
    n = len(series)
    series_mean = series.mean()
    numerator = np.sum((series[:n - lag] - series_mean) * (series[lag:] - series_mean))
    denominator = np.sum((series - series_mean) ** 2)
    return numerator / denominator


def acf_report(series: np.ndarray, max_lag: int = 5, label: str = "series") -> None:
    print(f"\nAutocorrelation of {label} at lags 1..{max_lag}:")
    for lag in range(1, max_lag + 1):
        ac = autocorrelation(series, lag)
        print(f"  lag={lag}: {ac:+.4f}")


# ---------------------------------------------------------------------------
# 4. MOVING AVERAGES (SMA & EMA)
# ---------------------------------------------------------------------------
def simple_moving_average(series: np.ndarray, window: int) -> np.ndarray:
    """SMA: unweighted average of the last `window` observations."""
    return np.array([series[i - window:i].mean() for i in range(window, len(series) + 1)])


def exponential_moving_average(series: np.ndarray, span: int) -> np.ndarray:
    """
    EMA: weights recent observations more heavily than old ones (unlike
    SMA, which weights every point in the window equally). alpha controls
    how fast old information is "forgotten".
    """
    alpha = 2 / (span + 1)
    ema = np.zeros_like(series, dtype=float)
    ema[0] = series[0]
    for t in range(1, len(series)):
        ema[t] = alpha * series[t] + (1 - alpha) * ema[t - 1]
    return ema


# ---------------------------------------------------------------------------
# 5. AR(1) MODEL: X_t = phi * X_(t-1) + noise
# ---------------------------------------------------------------------------
def simulate_ar1(num_steps: int, phi: float, noise_std: float = 1.0, seed: int = 3) -> np.ndarray:
    """
    An AR(1) (autoregressive, order 1) process: each value depends
    partly on the PREVIOUS value. phi controls the memory:
      phi = 0    -> pure noise (no memory at all)
      0 < phi < 1 -> mean-reverting (a widely used model for spreads,
                     interest rate deviations, some volatility measures)
      phi close to 1 -> looks almost like a random walk (long memory)
    """
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, noise_std, num_steps)
    series = np.zeros(num_steps)
    for t in range(1, num_steps):
        series[t] = phi * series[t - 1] + noise[t]
    return series


def estimate_ar1_phi(series: np.ndarray) -> float:
    """
    phi can be estimated with a simple linear regression of X_t on
    X_(t-1) -- literally the same OLS machinery from QuantBeginnings_11,
    now applied to a series regressed against its own past.
    """
    x_lagged = series[:-1]
    x_current = series[1:]
    numerator = np.sum(x_lagged * x_current)
    denominator = np.sum(x_lagged ** 2)
    return numerator / denominator


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_13: Time Series Basics ===")

    print("\n--- Random walk: rolling stats drift (non-stationary in LEVELS) ---")
    walk = simulate_random_walk(num_steps=500, step_std=1.0)
    means, stds = rolling_mean_std(walk, window=50)
    print(f"Rolling mean range across the walk: [{means.min():.2f}, {means.max():.2f}] "
          f"(a truly stationary series would stay roughly flat here)")

    print("\n--- But the STEP SIZES of a random walk are stationary & unpredictable ---")
    steps = np.diff(walk)
    acf_report(steps, max_lag=5, label="random-walk steps")

    print("\n--- AR(1) process: mean-reverting example (phi=0.6) ---")
    ar1_series = simulate_ar1(num_steps=500, phi=0.6)
    acf_report(ar1_series, max_lag=5, label="AR(1), phi=0.6")
    estimated_phi = estimate_ar1_phi(ar1_series)
    print(f"Estimated phi from data: {estimated_phi:.4f} (true phi was 0.6)")

    print("\n--- Moving averages on a noisy price series ---")
    rng = np.random.default_rng(9)
    prices = 100 + np.cumsum(rng.normal(0.05, 1.0, 60))
    sma = simple_moving_average(prices, window=10)
    ema = exponential_moving_average(prices, span=10)
    print(f"Last price: {prices[-1]:.2f}")
    print(f"SMA(10) latest: {sma[-1]:.2f}")
    print(f"EMA(10) latest: {ema[-1]:.2f}  (reacts faster to the newest prices than SMA)")


if __name__ == "__main__":
    run_demo()
