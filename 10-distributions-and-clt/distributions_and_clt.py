"""
QUANT BEGINNINGS 10 - PROBABILITY DISTRIBUTIONS & THE CENTRAL LIMIT THEOREM
==============================================================================
Continues from _08 (probability) and _09 (statistics). This file covers
the handful of DISTRIBUTIONS that show up in almost every quant model --
Uniform, Binomial, Poisson, Normal and Log-normal -- and then demonstrates
the single most important theorem in all of statistics: the CENTRAL LIMIT
THEOREM (CLT), which is *why* the normal distribution shows up everywhere
even when the underlying process isn't normal at all.
"""

import numpy as np
from scipy import stats


# ---------------------------------------------------------------------------
# 1. DISCRETE DISTRIBUTIONS
# ---------------------------------------------------------------------------
def uniform_discrete_demo():
    """Fair die: every outcome 1-6 equally likely."""
    dist = stats.randint(1, 7)   # scipy's discrete uniform, upper bound exclusive
    print(f"Fair die -> mean={dist.mean():.2f}, var={dist.var():.4f}, "
          f"P(roll <= 3)={dist.cdf(3):.4f}")


def binomial_demo():
    """
    Binomial(n, p): number of successes in n independent yes/no trials.
    Quant use: how many of your next 20 trades are winners, if each trade
    independently wins with probability p?
    """
    n, p = 20, 0.55  # 20 trades, 55% historical win rate
    dist = stats.binom(n, p)
    print(f"\nBinomial(n={n}, p={p}): mean={dist.mean():.2f}, "
          f"std={dist.std():.4f}")
    print(f"P(at least 15 winning trades) = {1 - dist.cdf(14):.4f}")


def poisson_demo():
    """
    Poisson(lambda): number of events in a fixed interval, given a
    constant average rate. Quant use: number of large orders hitting the
    book per minute, or number of trade signals firing per day.
    """
    lam = 4.2  # average of 4.2 large orders per minute
    dist = stats.poisson(lam)
    print(f"\nPoisson(lambda={lam}): mean={dist.mean():.2f}, var={dist.var():.4f}")
    print(f"P(exactly 6 large orders in a minute) = {dist.pmf(6):.4f}")
    print(f"P(more than 8 large orders in a minute) = {1 - dist.cdf(8):.4f}")


# ---------------------------------------------------------------------------
# 2. CONTINUOUS DISTRIBUTIONS
# ---------------------------------------------------------------------------
def normal_demo():
    """
    Normal(mu, sigma): the classic bell curve. Quant use: modeling daily
    RETURNS (approximately) and z-scores for anomaly detection.
    """
    mu, sigma = 0.0005, 0.02   # small positive daily drift, 2% daily vol
    dist = stats.norm(mu, sigma)
    print(f"\nNormal(mu={mu}, sigma={sigma}):")
    print(f"P(return < -3%) = {dist.cdf(-0.03):.5f}  (a 'bad day' probability)")
    print(f"95% confidence interval for tomorrow's return: "
          f"[{dist.ppf(0.025):.4f}, {dist.ppf(0.975):.4f}]")


def lognormal_demo():
    """
    Log-normal: if log(X) is normal, X itself is log-normal -- ALWAYS
    positive, right-skewed. This is exactly why Black-Scholes assumes
    STOCK PRICES are log-normal: a price can't go negative, but it can
    spike arbitrarily high.
    """
    mu, sigma = np.log(100), 0.25   # centered so median price ~= 100
    dist = stats.lognorm(s=sigma, scale=np.exp(mu))
    print(f"\nLog-normal stock price model (median=100, sigma={sigma}):")
    print(f"Median price: {dist.median():.2f}")
    print(f"Mean price: {dist.mean():.2f}  (mean > median -> right-skewed)")
    print(f"P(price > 150) = {1 - dist.cdf(150):.4f}")


# ---------------------------------------------------------------------------
# 3. CENTRAL LIMIT THEOREM (CLT)
# ---------------------------------------------------------------------------
def demonstrate_clt(num_dice: int, num_samples: int = 20_000, seed: int = 7):
    """
    Rolls `num_dice` fair dice and sums them, `num_samples` times. A
    single die roll is UNIFORM (flat), not normal at all -- but the SUM
    of many dice becomes approximately NORMAL as num_dice grows. This is
    the CLT: sums (or averages) of many independent random variables
    tend toward a normal distribution, regardless of the original shape.
    """
    rng = np.random.default_rng(seed)
    rolls = rng.integers(1, 7, size=(num_samples, num_dice))
    sums = rolls.sum(axis=1)

    empirical_mean = sums.mean()
    empirical_std = sums.std()

    # theoretical mean/std for the sum of `num_dice` fair dice
    theoretical_mean = num_dice * 3.5
    theoretical_std = (num_dice * ((6 ** 2 - 1) / 12)) ** 0.5

    # how close is the empirical distribution to a normal with the same
    # mean/std? A quick check: fraction of samples within 1 std of mean
    # should be close to ~68% for a true normal.
    within_1_std = np.mean(np.abs(sums - empirical_mean) <= empirical_std)

    print(f"\nSum of {num_dice} dice, {num_samples} trials:")
    print(f"  Empirical mean={empirical_mean:.3f} (theory={theoretical_mean:.3f})")
    print(f"  Empirical std ={empirical_std:.3f} (theory={theoretical_std:.3f})")
    print(f"  Fraction within 1 std of mean: {within_1_std:.3f} "
          f"(true normal -> ~0.683)")


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_10: Probability Distributions & CLT ===")

    print("\n--- Discrete distributions ---")
    uniform_discrete_demo()
    binomial_demo()
    poisson_demo()

    print("\n--- Continuous distributions ---")
    normal_demo()
    lognormal_demo()

    print("\n--- Central Limit Theorem: sum of dice converging to normal ---")
    demonstrate_clt(num_dice=1)     # a single die: clearly NOT normal (flat)
    demonstrate_clt(num_dice=5)     # a few dice: starting to look bell-shaped
    demonstrate_clt(num_dice=30)    # many dice: very close to normal


if __name__ == "__main__":
    run_demo()
