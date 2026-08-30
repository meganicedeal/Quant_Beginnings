"""
QUANT BEGINNINGS 08 - PROBABILITY FOUNDATIONS
================================================
QuantBeginnings_01 through _07 built up PROGRAMMING skills. Starting
here, the series shifts to the MATH & STATS a quant researcher actually
needs day to day -- beginning with probability, the single most tested
subject in quant interviews (Jane Street included).

Covers: combinatorics (permutations/combinations), the basic axioms of
probability, conditional probability, Bayes' theorem, random variables,
and expected value / variance -- each one demonstrated on a classic
interview-style problem, verified two ways: an ANALYTICAL formula and a
MONTE CARLO simulation that should converge to the same answer.
"""

import math
import random
from fractions import Fraction


# ---------------------------------------------------------------------------
# 1. COMBINATORICS: permutations & combinations
# ---------------------------------------------------------------------------
def permutations(n: int, r: int) -> int:
    """Number of ORDERED arrangements of r items chosen from n. nPr = n!/(n-r)!"""
    return math.factorial(n) // math.factorial(n - r)


def combinations(n: int, r: int) -> int:
    """Number of UNORDERED selections of r items from n. nCr = n!/(r!(n-r)!)"""
    return math.comb(n, r)  # Python's built-in does exactly this


def poker_hand_probability() -> Fraction:
    """
    Classic combinatorics interview question: probability of being dealt
    a 4-of-a-kind in a 5-card poker hand from a standard 52-card deck.
    """
    total_hands = combinations(52, 5)
    # choose the rank (13 ways), all 4 suits of that rank, plus 1 more card
    # from the remaining 48 cards
    four_of_a_kind_hands = 13 * combinations(48, 1)
    return Fraction(four_of_a_kind_hands, total_hands)


# ---------------------------------------------------------------------------
# 2. AXIOMS OF PROBABILITY: complement, union, intersection
# ---------------------------------------------------------------------------
def complement(p_event: float) -> float:
    """P(not A) = 1 - P(A)"""
    return 1 - p_event


def union(p_a: float, p_b: float, p_a_and_b: float) -> float:
    """P(A or B) = P(A) + P(B) - P(A and B)  (inclusion-exclusion)"""
    return p_a + p_b - p_a_and_b


# ---------------------------------------------------------------------------
# 3. CONDITIONAL PROBABILITY & BAYES' THEOREM
# ---------------------------------------------------------------------------
def conditional_probability(p_a_and_b: float, p_b: float) -> float:
    """P(A | B) = P(A and B) / P(B)"""
    return p_a_and_b / p_b


def bayes_theorem(p_b_given_a: float, p_a: float, p_b: float) -> float:
    """P(A | B) = P(B | A) * P(A) / P(B) -- the workhorse of quant signal updating."""
    return (p_b_given_a * p_a) / p_b


def insider_information_problem():
    """
    Classic Bayes setup: a trading signal is right 90% of the time. Only
    5% of stocks it flags actually move. If it flags a stock, what's the
    real probability the stock moves? (Base-rate fallacy demonstration --
    a HUGE lesson for quants: a "good" signal can still mostly be noise.)
    """
    p_move = 0.05                 # prior: 5% of stocks move on a given day
    p_flag_given_move = 0.90      # signal correctly flags 90% of movers
    p_flag_given_no_move = 0.10   # false positive rate: 10%

    p_flag = p_flag_given_move * p_move + p_flag_given_no_move * (1 - p_move)
    p_move_given_flag = bayes_theorem(p_flag_given_move, p_move, p_flag)
    return p_move_given_flag


# ---------------------------------------------------------------------------
# 4. RANDOM VARIABLES, EXPECTED VALUE & VARIANCE (manual, no libraries)
# ---------------------------------------------------------------------------
def expected_value(outcomes: list, probabilities: list) -> float:
    """E[X] = sum(x_i * P(x_i)) -- the probability-weighted average outcome."""
    return sum(x * p for x, p in zip(outcomes, probabilities))


def variance(outcomes: list, probabilities: list) -> float:
    """Var(X) = E[X^2] - (E[X])^2"""
    mean = expected_value(outcomes, probabilities)
    mean_of_squares = expected_value([x ** 2 for x in outcomes], probabilities)
    return mean_of_squares - mean ** 2


def dice_game_expected_value() -> float:
    """
    Classic interview brainteaser: roll a fair die. You win $x if it lands
    on x, EXCEPT rolling a 1 loses you $6. What's the expected value?
    """
    outcomes = [-6, 2, 3, 4, 5, 6]         # payoff for rolling 1,2,3,4,5,6
    probabilities = [1 / 6] * 6
    return expected_value(outcomes, probabilities)


# ---------------------------------------------------------------------------
# 5. MONTE CARLO VERIFICATION (ties back to QuantBeginnings_05's simulation ideas)
# ---------------------------------------------------------------------------
def simulate_dice_game(num_trials: int = 200_000) -> float:
    """Simulates the dice game above and returns the average payoff."""
    total = 0
    for _ in range(num_trials):
        roll = random.randint(1, 6)
        total += -6 if roll == 1 else roll
    return total / num_trials


def simulate_poker_four_of_a_kind(num_trials: int = 200_000) -> float:
    """
    Brute-force simulation: shuffles a real 52-card deck and checks for
    4-of-a-kind in the first 5 cards, to sanity-check the analytical
    combinatorics answer above.
    """
    deck = [(rank, suit) for rank in range(13) for suit in range(4)]
    hits = 0
    for _ in range(num_trials):
        random.shuffle(deck)
        hand = deck[:5]
        ranks = [card[0] for card in hand]
        if any(ranks.count(r) == 4 for r in set(ranks)):
            hits += 1
    return hits / num_trials


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_08: Probability Foundations ===\n")

    print("--- Combinatorics ---")
    p_analytical = poker_hand_probability()
    print(f"P(4-of-a-kind) analytical: {p_analytical} ~= {float(p_analytical):.6f}")
    random.seed(1)
    p_simulated = simulate_poker_four_of_a_kind(num_trials=100_000)
    print(f"P(4-of-a-kind) simulated (100k hands): {p_simulated:.6f}")

    print("\n--- Union / complement ---")
    p_up = 0.55       # P(stock A up today)
    p_down_other = 0.40  # P(stock B down today), unrelated example
    print(f"P(not A up) = {complement(p_up):.2f}")

    print("\n--- Bayes' theorem: base-rate fallacy in a trading signal ---")
    posterior = insider_information_problem()
    print(f"P(stock actually moves | signal fired) = {posterior:.4f} "
          f"(signal 'accuracy' looked like 90%, real hit-rate is much lower!)")

    print("\n--- Expected value & variance: the dice game ---")
    ev = dice_game_expected_value()
    outcomes = [-6, 2, 3, 4, 5, 6]
    probs = [1 / 6] * 6
    var = variance(outcomes, probs)
    print(f"Analytical E[X] = {ev:.4f}, Var(X) = {var:.4f}")
    sim_ev = simulate_dice_game()
    print(f"Simulated average payoff (200k trials) = {sim_ev:.4f}")


if __name__ == "__main__":
    run_demo()
