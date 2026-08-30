"""
QUANT BEGINNINGS 12 - CALCULUS FOR QUANT: THE GREEKS & OPTIMIZATION
======================================================================
Continues from _11 (regression). This file covers the CALCULUS a quant
actually uses: NUMERICAL DIFFERENTIATION, the option "GREEKS" (which are
literally just derivatives of the Black-Scholes price with respect to
its inputs), a TAYLOR SERIES approximation, and basic OPTIMIZATION via
GRADIENT DESCENT.
"""

import numpy as np
from scipy.stats import norm


# ---------------------------------------------------------------------------
# 1. THE BLACK-SCHOLES FORMULA (closed form, used as our "function to
#    differentiate" for the rest of the file)
# ---------------------------------------------------------------------------
def black_scholes_call(spot, strike, time_to_expiry, rate, volatility):
    """Standard European call price under Black-Scholes assumptions."""
    d1 = (np.log(spot / strike) + (rate + 0.5 * volatility ** 2) * time_to_expiry) \
        / (volatility * np.sqrt(time_to_expiry))
    d2 = d1 - volatility * np.sqrt(time_to_expiry)
    return spot * norm.cdf(d1) - strike * np.exp(-rate * time_to_expiry) * norm.cdf(d2)


# ---------------------------------------------------------------------------
# 2. NUMERICAL DIFFERENTIATION (finite differences)
# ---------------------------------------------------------------------------
def numerical_derivative(f, x: float, h: float = 1e-5) -> float:
    """
    Central difference approximation of f'(x): (f(x+h) - f(x-h)) / 2h.
    This is calculus WITHOUT needing the analytical derivative formula --
    incredibly useful when a pricing model is too complex to differentiate
    by hand (e.g. an exotic option with no closed form).
    """
    return (f(x + h) - f(x - h)) / (2 * h)


def numerical_second_derivative(f, x: float, h: float = 1e-3) -> float:
    """Central difference approximation of f''(x)."""
    return (f(x + h) - 2 * f(x) + f(x - h)) / (h ** 2)


# ---------------------------------------------------------------------------
# 3. THE GREEKS -- each one is literally a partial derivative of price
# ---------------------------------------------------------------------------
def compute_greeks_numerically(spot, strike, time_to_expiry, rate, volatility) -> dict:
    """
    Every Greek below is computed WITHOUT knowing the analytical Black-
    Scholes derivative formulas -- just by nudging one input at a time
    and measuring how the price reacts. This is exactly how you'd risk a
    pricing model that has no closed-form Greeks at all.
    """
    price_fn_of_spot = lambda s: black_scholes_call(s, strike, time_to_expiry, rate, volatility)
    price_fn_of_vol = lambda v: black_scholes_call(spot, strike, time_to_expiry, rate, v)
    price_fn_of_time = lambda t: black_scholes_call(spot, strike, t, rate, volatility)

    delta = numerical_derivative(price_fn_of_spot, spot)            # dPrice/dSpot
    gamma = numerical_second_derivative(price_fn_of_spot, spot)     # d^2Price/dSpot^2
    vega = numerical_derivative(price_fn_of_vol, volatility)        # dPrice/dVol
    # theta is usually quoted as the price DECAY as time passes (time_to_expiry shrinks)
    theta = -numerical_derivative(price_fn_of_time, time_to_expiry)

    return {"delta": delta, "gamma": gamma, "vega": vega, "theta": theta}


def compute_greeks_analytically(spot, strike, time_to_expiry, rate, volatility) -> dict:
    """The textbook closed-form Greek formulas, used here to VERIFY the
    numerical (finite-difference) versions above are actually correct."""
    d1 = (np.log(spot / strike) + (rate + 0.5 * volatility ** 2) * time_to_expiry) \
        / (volatility * np.sqrt(time_to_expiry))
    d2 = d1 - volatility * np.sqrt(time_to_expiry)

    delta = norm.cdf(d1)
    gamma = norm.pdf(d1) / (spot * volatility * np.sqrt(time_to_expiry))
    vega = spot * norm.pdf(d1) * np.sqrt(time_to_expiry)
    theta = (-(spot * norm.pdf(d1) * volatility) / (2 * np.sqrt(time_to_expiry))
             - rate * strike * np.exp(-rate * time_to_expiry) * norm.cdf(d2))

    return {"delta": delta, "gamma": gamma, "vega": vega, "theta": theta}


# ---------------------------------------------------------------------------
# 4. TAYLOR SERIES APPROXIMATION
# ---------------------------------------------------------------------------
def taylor_price_change_estimate(spot, strike, time_to_expiry, rate, volatility, spot_move) -> float:
    """
    A 2nd-order Taylor expansion of price around the current spot:
        Price(S + dS) ~= Price(S) + Delta*dS + 0.5*Gamma*dS^2
    This is EXACTLY what "delta-gamma hedging" is: approximating how an
    option's price will move for a given move in the underlying, using
    only the Greeks you already computed -- no need to re-run the full
    pricing model for every hypothetical scenario.
    """
    base_price = black_scholes_call(spot, strike, time_to_expiry, rate, volatility)
    greeks = compute_greeks_analytically(spot, strike, time_to_expiry, rate, volatility)
    estimated_new_price = (base_price
                            + greeks["delta"] * spot_move
                            + 0.5 * greeks["gamma"] * spot_move ** 2)
    actual_new_price = black_scholes_call(spot + spot_move, strike, time_to_expiry, rate, volatility)
    return estimated_new_price, actual_new_price


# ---------------------------------------------------------------------------
# 5. OPTIMIZATION: GRADIENT DESCENT (used here to "calibrate" implied vol)
# ---------------------------------------------------------------------------
def implied_volatility_via_gradient_descent(market_price, spot, strike, time_to_expiry, rate,
                                             initial_guess=0.3, learning_rate=2.0, iterations=200):
    """
    Finds the volatility that makes Black-Scholes match an observed
    market price -- the "implied volatility" every options trader quotes
    instead of a raw price. Solved here with plain GRADIENT DESCENT:
    repeatedly nudge vol in the direction that reduces the pricing error,
    using the numerical derivative (Vega) as the "slope" to follow.
    """
    vol = initial_guess
    for i in range(iterations):
        price = black_scholes_call(spot, strike, time_to_expiry, rate, vol)
        error = price - market_price                      # how far off we are
        vega = numerical_derivative(
            lambda v: black_scholes_call(spot, strike, time_to_expiry, rate, v), vol
        )
        if abs(vega) < 1e-8:
            break
        vol -= learning_rate * error / vega * 0.5          # gradient descent step (damped)
        vol = max(vol, 1e-4)                                # keep volatility positive
    return vol


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_12: Calculus for Quant (Greeks & Optimization) ===\n")

    spot, strike, T, r, vol = 100.0, 100.0, 0.5, 0.03, 0.25
    price = black_scholes_call(spot, strike, T, r, vol)
    print(f"Black-Scholes call price: {price:.4f}")

    print("\n--- Greeks: numerical (finite difference) vs analytical formulas ---")
    numeric = compute_greeks_numerically(spot, strike, T, r, vol)
    analytic = compute_greeks_analytically(spot, strike, T, r, vol)
    for greek in ["delta", "gamma", "vega", "theta"]:
        print(f"  {greek:6s}: numerical={numeric[greek]:.6f}, "
              f"analytical={analytic[greek]:.6f}")

    print("\n--- Taylor series price approximation (delta-gamma hedge check) ---")
    for move in [1.0, 5.0, -5.0]:
        estimate, actual = taylor_price_change_estimate(spot, strike, T, r, vol, move)
        print(f"  Spot move {move:+.1f}: Taylor estimate={estimate:.4f}, "
              f"actual re-priced={actual:.4f}, error={abs(estimate - actual):.5f}")

    print("\n--- Gradient descent: solving for implied volatility ---")
    true_market_price = black_scholes_call(spot, strike, T, r, 0.35)  # pretend true vol = 35%
    solved_vol = implied_volatility_via_gradient_descent(
        true_market_price, spot, strike, T, r, initial_guess=0.20
    )
    print(f"  Market price observed: {true_market_price:.4f}")
    print(f"  True volatility used to generate it: 0.3500")
    print(f"  Volatility recovered via gradient descent: {solved_vol:.4f}")


if __name__ == "__main__":
    run_demo()
