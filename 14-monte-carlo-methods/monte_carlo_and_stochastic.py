"""
QUANT BEGINNINGS 14 - MONTE CARLO METHODS & STOCHASTIC PROCESSES
====================================================================
The last "new concepts" file before the math/stats capstone. Ties
together everything from _08 through _13 (probability, distributions,
CLT, calculus) into MONTE CARLO SIMULATION: the LAW OF LARGE NUMBERS,
GEOMETRIC BROWNIAN MOTION (the stochastic process behind Black-Scholes),
Monte Carlo OPTION PRICING compared against the closed-form formula, and
a basic VARIANCE REDUCTION technique (antithetic variates).
"""

import numpy as np
from scipy.stats import norm


# ---------------------------------------------------------------------------
# 1. THE LAW OF LARGE NUMBERS (why Monte Carlo works at all)
# ---------------------------------------------------------------------------
def estimate_pi_via_monte_carlo(num_points: int, seed: int = 0) -> float:
    """
    The classic teaching example: randomly throw darts into a unit
    square, count what fraction land inside the inscribed circle
    (area = pi/4). As num_points grows, the estimate converges to the
    true pi -- the LAW OF LARGE NUMBERS in action, and the exact same
    convergence principle behind every Monte Carlo pricing model.
    """
    rng = np.random.default_rng(seed)
    x = rng.uniform(-1, 1, num_points)
    y = rng.uniform(-1, 1, num_points)
    inside_circle = (x ** 2 + y ** 2) <= 1
    return 4 * inside_circle.mean()


# ---------------------------------------------------------------------------
# 2. GEOMETRIC BROWNIAN MOTION (GBM) -- the standard stock price model
# ---------------------------------------------------------------------------
def simulate_gbm_paths(spot, drift, volatility, time_horizon, num_steps, num_paths, seed=0) -> np.ndarray:
    """
    dS = drift * S * dt + volatility * S * dW
    Discretized: S_(t+1) = S_t * exp((drift - 0.5*vol^2)*dt + vol*sqrt(dt)*Z)
    This is precisely the log-normal price model from QuantBeginnings_10,
    but now unrolled over TIME instead of a single snapshot -- Z is a
    fresh standard-normal random shock at every single step.
    """
    dt = time_horizon / num_steps
    rng = np.random.default_rng(seed)
    z = rng.standard_normal((num_paths, num_steps))

    log_returns = (drift - 0.5 * volatility ** 2) * dt + volatility * np.sqrt(dt) * z
    log_paths = np.cumsum(log_returns, axis=1)
    paths = spot * np.exp(log_paths)
    # prepend the starting spot price as time 0 for every path
    return np.column_stack([np.full(num_paths, spot), paths])


# ---------------------------------------------------------------------------
# 3. MONTE CARLO OPTION PRICING vs THE BLACK-SCHOLES CLOSED FORM
# ---------------------------------------------------------------------------
def black_scholes_call(spot, strike, time_to_expiry, rate, volatility):
    d1 = (np.log(spot / strike) + (rate + 0.5 * volatility ** 2) * time_to_expiry) \
        / (volatility * np.sqrt(time_to_expiry))
    d2 = d1 - volatility * np.sqrt(time_to_expiry)
    return spot * norm.cdf(d1) - strike * np.exp(-rate * time_to_expiry) * norm.cdf(d2)


def monte_carlo_call_price(spot, strike, time_to_expiry, rate, volatility,
                            num_simulations, seed=1, antithetic=False):
    """
    Prices a European call by:
      1. simulating many possible final stock prices under the
         RISK-NEUTRAL measure (drift = risk-free rate, per no-arbitrage
         pricing theory),
      2. computing the payoff max(S_T - K, 0) for each simulated path,
      3. averaging the payoffs and discounting back to today.
    This needs NO closed-form formula at all -- which is exactly why
    Monte Carlo is used for exotic payoffs that Black-Scholes can't
    handle analytically.
    """
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(num_simulations)

    if antithetic:
        # ANTITHETIC VARIATES: pair each random shock Z with its mirror
        # -Z. This cancels out some sampling noise for free, reducing
        # variance without needing any extra simulations.
        z = np.concatenate([z, -z])

    final_prices = spot * np.exp((rate - 0.5 * volatility ** 2) * time_to_expiry
                                  + volatility * np.sqrt(time_to_expiry) * z)
    payoffs = np.maximum(final_prices - strike, 0)
    discounted_price = np.exp(-rate * time_to_expiry) * payoffs.mean()
    standard_error = np.exp(-rate * time_to_expiry) * payoffs.std() / np.sqrt(len(payoffs))
    return discounted_price, standard_error


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_14: Monte Carlo Methods & Stochastic Processes ===\n")

    print("--- Law of large numbers: estimating pi ---")
    for n in [100, 10_000, 1_000_000]:
        estimate = estimate_pi_via_monte_carlo(n)
        print(f"  {n:>9,} points -> pi estimate = {estimate:.5f} "
              f"(error = {abs(estimate - np.pi):.5f})")

    print("\n--- Geometric Brownian Motion: a few simulated price paths ---")
    paths = simulate_gbm_paths(spot=100, drift=0.05, volatility=0.25,
                                time_horizon=1.0, num_steps=252, num_paths=5)
    for i, path in enumerate(paths):
        print(f"  Path {i}: start={path[0]:.2f}, end={path[-1]:.2f}")

    print("\n--- Monte Carlo option pricing vs Black-Scholes closed form ---")
    spot, strike, T, r, vol = 100.0, 100.0, 1.0, 0.03, 0.25
    bs_price = black_scholes_call(spot, strike, T, r, vol)
    print(f"Black-Scholes closed-form price: {bs_price:.4f}")

    for n in [1_000, 100_000, 1_000_000]:
        mc_price, se = monte_carlo_call_price(spot, strike, T, r, vol, num_simulations=n)
        print(f"  MC ({n:>9,} sims): price={mc_price:.4f} +/- {1.96 * se:.4f} "
              f"(95% CI), error vs BS = {abs(mc_price - bs_price):.4f}")

    print("\n--- Variance reduction: antithetic variates ---")
    plain_price, plain_se = monte_carlo_call_price(spot, strike, T, r, vol, num_simulations=50_000, antithetic=False)
    anti_price, anti_se = monte_carlo_call_price(spot, strike, T, r, vol, num_simulations=25_000, antithetic=True)
    print(f"  Plain MC (50,000 draws):      price={plain_price:.4f}, std error={plain_se:.5f}")
    print(f"  Antithetic MC (25,000 pairs): price={anti_price:.4f}, std error={anti_se:.5f}")
    print("  (antithetic variates hit similar accuracy with HALF the random draws)")


if __name__ == "__main__":
    run_demo()
