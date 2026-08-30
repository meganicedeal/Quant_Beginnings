"""
montecarlo.py
--------------
Recap + reuse of QuantBeginnings_14: GBM path simulation and Monte Carlo
option pricing with a confidence interval.
"""

import numpy as np


def simulate_gbm_terminal_prices(spot, rate, volatility, time_to_expiry, num_simulations, seed=0) -> np.ndarray:
    """Simulates only the FINAL price of each path under the risk-neutral
    measure (drift = risk-free rate) -- all that's needed to price a
    European option, without simulating every intermediate step."""
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(num_simulations)
    return spot * np.exp((rate - 0.5 * volatility ** 2) * time_to_expiry
                          + volatility * np.sqrt(time_to_expiry) * z)


def monte_carlo_call_price(spot, strike, time_to_expiry, rate, volatility,
                            num_simulations=200_000, seed=1) -> tuple:
    final_prices = simulate_gbm_terminal_prices(
        spot, rate, volatility, time_to_expiry, num_simulations, seed
    )
    payoffs = np.maximum(final_prices - strike, 0)
    discounted = np.exp(-rate * time_to_expiry) * payoffs
    price = float(discounted.mean())
    std_error = float(discounted.std() / np.sqrt(num_simulations))
    ci_95 = (price - 1.96 * std_error, price + 1.96 * std_error)
    return price, std_error, ci_95
