"""
calculus.py
-----------
Recap + reuse of QuantBeginnings_12: Black-Scholes pricing and its
analytical Greeks (the derivatives that make up option risk management).
"""

import numpy as np
from scipy.stats import norm


def black_scholes_call(spot, strike, time_to_expiry, rate, volatility) -> float:
    d1 = (np.log(spot / strike) + (rate + 0.5 * volatility ** 2) * time_to_expiry) \
        / (volatility * np.sqrt(time_to_expiry))
    d2 = d1 - volatility * np.sqrt(time_to_expiry)
    return float(spot * norm.cdf(d1) - strike * np.exp(-rate * time_to_expiry) * norm.cdf(d2))


def greeks(spot, strike, time_to_expiry, rate, volatility) -> dict:
    d1 = (np.log(spot / strike) + (rate + 0.5 * volatility ** 2) * time_to_expiry) \
        / (volatility * np.sqrt(time_to_expiry))
    d2 = d1 - volatility * np.sqrt(time_to_expiry)

    delta = norm.cdf(d1)
    gamma = norm.pdf(d1) / (spot * volatility * np.sqrt(time_to_expiry))
    vega = spot * norm.pdf(d1) * np.sqrt(time_to_expiry)
    theta = (-(spot * norm.pdf(d1) * volatility) / (2 * np.sqrt(time_to_expiry))
             - rate * strike * np.exp(-rate * time_to_expiry) * norm.cdf(d2))

    return {"delta": float(delta), "gamma": float(gamma),
            "vega": float(vega), "theta": float(theta)}
