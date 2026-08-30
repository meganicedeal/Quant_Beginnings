"""
probability.py
---------------
Recap + reuse of QuantBeginnings_08: combinatorics and Bayes' theorem.
"""

import math


def combinations(n: int, r: int) -> int:
    return math.comb(n, r)


def bayes_theorem(p_b_given_a: float, p_a: float, p_b: float) -> float:
    """P(A | B) = P(B | A) * P(A) / P(B)"""
    return (p_b_given_a * p_a) / p_b


def birthday_problem(num_people: int) -> float:
    """
    P(at least two people in a room of `num_people` share a birthday),
    assuming 365 equally likely birthdays and no leap years. Solved via
    the COMPLEMENT: it's much easier to compute P(all different) and
    subtract from 1 than to compute the "at least one match" event directly.
    """
    p_all_different = 1.0
    for i in range(num_people):
        p_all_different *= (365 - i) / 365
    return 1 - p_all_different
