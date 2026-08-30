"""
QUANT BEGINNINGS - MATH & STATS CAPSTONE
===========================================
Summarizes QuantBeginnings_08 through _14 in one report:
  1. Descriptive statistics + CAPM beta on a small set of simulated assets
  2. Markowitz portfolio optimization (min-variance + tangency portfolios)
  3. Black-Scholes option pricing with analytical Greeks
  4. Monte Carlo option pricing, cross-checked against Black-Scholes
  5. The interview brainteaser drill (Monty Hall, HH waiting time,
     gambler's ruin, geometric waiting time) -- the part built
     specifically to help with quant interview prep.
"""

import numpy as np

from quant_math_toolkit import statistics, linalg, calculus, montecarlo, brainteasers


def main():
    rng = np.random.default_rng(42)
    print("############################################################")
    print("#   QUANT BEGINNINGS - MATH & STATS CAPSTONE (QB_08 - QB_14) #")
    print("############################################################\n")

    # -----------------------------------------------------------------
    # 1. Descriptive statistics + CAPM beta
    # -----------------------------------------------------------------
    print("=== 1. Descriptive Statistics & CAPM Beta ===")
    n_days = 500
    market = rng.normal(0.0004, 0.01, n_days)
    tickers = ["JSQ", "DRW", "HRT"]
    betas_true = [1.4, 0.8, 1.05]
    idio_vols = [0.010, 0.006, 0.008]

    returns_by_ticker = {}
    for ticker, beta_true, idio_vol in zip(tickers, betas_true, idio_vols):
        returns_by_ticker[ticker] = beta_true * market + rng.normal(0, idio_vol, n_days)

    for ticker in tickers:
        stats_ = statistics.descriptive_stats(returns_by_ticker[ticker])
        alpha, beta, r2 = statistics.capm_beta(market, returns_by_ticker[ticker])
        print(f"  {ticker}: mean={stats_['mean']:.5f} std={stats_['std']:.5f} "
              f"skew={stats_['skew']:.3f} kurt={stats_['kurtosis']:.3f} "
              f"| beta={beta:.3f} R^2={r2:.3f}")

    # -----------------------------------------------------------------
    # 2. Markowitz portfolio optimization
    # -----------------------------------------------------------------
    print("\n=== 2. Markowitz Portfolio Optimization ===")
    returns_matrix = np.vstack([returns_by_ticker[t] for t in tickers])
    cov = linalg.covariance_matrix(returns_matrix)
    expected_returns = returns_matrix.mean(axis=1) * 252   # annualized
    cov_annual = cov * 252

    min_var_weights = linalg.min_variance_portfolio(cov_annual)
    tangency_weights = linalg.tangency_portfolio(cov_annual, expected_returns, risk_free_rate=0.03)

    print(f"  Tickers: {tickers}")
    print(f"  Min-variance weights:  {np.round(min_var_weights, 3)}")
    print(f"  Tangency (max Sharpe): {np.round(tangency_weights, 3)}")

    min_var_stats = linalg.portfolio_stats(min_var_weights, expected_returns, cov_annual)
    tangency_stats = linalg.portfolio_stats(tangency_weights, expected_returns, cov_annual)
    print(f"  Min-variance portfolio: return={min_var_stats['return']:.4f}, "
          f"vol={min_var_stats['volatility']:.4f}")
    print(f"  Tangency portfolio:     return={tangency_stats['return']:.4f}, "
          f"vol={tangency_stats['volatility']:.4f}")

    # -----------------------------------------------------------------
    # 3 & 4. Black-Scholes + Greeks + Monte Carlo cross-check
    # -----------------------------------------------------------------
    print("\n=== 3. Black-Scholes Pricing + Greeks ===")
    spot, strike, T, r, vol = 100.0, 105.0, 0.75, 0.03, 0.28
    bs_price = calculus.black_scholes_call(spot, strike, T, r, vol)
    the_greeks = calculus.greeks(spot, strike, T, r, vol)
    print(f"  Call price: {bs_price:.4f}")
    for name, value in the_greeks.items():
        print(f"  {name.capitalize():6s}: {value:.5f}")

    print("\n=== 4. Monte Carlo Pricing Cross-Check ===")
    mc_price, se, ci = montecarlo.monte_carlo_call_price(spot, strike, T, r, vol)
    print(f"  Monte Carlo price: {mc_price:.4f} (95% CI: [{ci[0]:.4f}, {ci[1]:.4f}])")
    print(f"  Black-Scholes price: {bs_price:.4f}  |  difference: {abs(mc_price - bs_price):.4f}")

    # -----------------------------------------------------------------
    # 5. Interview brainteaser drill
    # -----------------------------------------------------------------
    print("\n=== 5. Interview Brainteaser Drill ===")
    brainteasers.run_drill(num_trials=100_000)

    print("\n############################################################")
    print("# Capstone complete. Re-run this file any time as a refresher #")
    print("# and re-run brainteasers.py on its own as a standalone drill. #")
    print("############################################################")


if __name__ == "__main__":
    main()
