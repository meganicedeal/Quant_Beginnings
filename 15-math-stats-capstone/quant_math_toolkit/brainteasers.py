"""
brainteasers.py
----------------
THE INTERVIEW-PREP DRILL. A curated set of classic quant / trading
interview probability puzzles (the style Jane Street and similar firms
are famous for). Each puzzle is solved TWO ways:
  1. an ANALYTICAL closed-form derivation (what you'd say out loud in an
     interview), and
  2. a MONTE CARLO simulation that should converge to the same number
     (a great way to sanity-check your own reasoning when practicing
     alone, with no interviewer to confirm your answer).

Run this module's demo repeatedly, try to derive each analytical answer
YOURSELF before reading it, then check against both the formula and the
simulation.
"""

import numpy as np


# ---------------------------------------------------------------------------
# 1. MONTY HALL PROBLEM
# ---------------------------------------------------------------------------
def monty_hall_analytical() -> dict:
    """
    3 doors, 1 car. You pick a door, host opens a different door with a
    goat, then asks if you want to SWITCH. Counter-intuitive answer:
    switching wins 2/3 of the time, staying wins only 1/3.
    Reasoning: your first pick has a 1/3 chance of being the car. That
    1/3 vs 2/3 split NEVER changes -- the host revealing a goat just
    concentrates the other door's probability, it doesn't create new
    information about your original door.
    """
    return {"stay_win_prob": 1 / 3, "switch_win_prob": 2 / 3}


def monty_hall_simulate(num_trials: int, switch: bool, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    wins = 0
    for _ in range(num_trials):
        car_door = rng.integers(0, 3)
        player_choice = rng.integers(0, 3)
        # host opens a goat door that is neither the car nor the player's pick
        remaining = [d for d in range(3) if d != player_choice and d != car_door]
        host_opens = rng.choice(remaining)
        if switch:
            final_choice = [d for d in range(3) if d != player_choice and d != host_opens][0]
        else:
            final_choice = player_choice
        if final_choice == car_door:
            wins += 1
    return wins / num_trials


# ---------------------------------------------------------------------------
# 2. EXPECTED FLIPS TO GET "HEADS-HEADS" (HH)
# ---------------------------------------------------------------------------
def expected_flips_to_hh_analytical() -> float:
    """
    Classic Markov-chain / state-based reasoning:
    Let E = expected flips to reach HH from the start.
    Let E_H = expected additional flips once you've just seen one H.
    From "just saw H": flip again -> H (prob 1/2, done, +1) or T (prob
    1/2, back to start, +1 + E).
        E_H = 1 + 0.5*0 + 0.5*E
    From start: flip -> H (prob 1/2, go to E_H state, +1) or T (prob 1/2,
    still at start, +1 + E).
        E = 1 + 0.5*E_H + 0.5*E
    Solving these two equations gives E = 6.
    """
    return 6.0


def simulate_flips_to_hh(num_trials: int, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    total_flips = 0
    for _ in range(num_trials):
        flips = 0
        last = None
        while True:
            flips += 1
            current = rng.integers(0, 2)  # 1 = Heads, 0 = Tails
            if last == 1 and current == 1:
                break
            last = current
        total_flips += flips
    return total_flips / num_trials


# ---------------------------------------------------------------------------
# 3. GAMBLER'S RUIN
# ---------------------------------------------------------------------------
def gamblers_ruin_analytical(start_capital: int, target: int, p_win: float = 0.5) -> float:
    """
    You start with `start_capital`, each bet you win/lose $1 with
    probability p_win / (1-p_win), and you stop at $0 or at `target`.
    For a FAIR game (p_win = 0.5), the probability of reaching `target`
    before going broke is simply start_capital / target (a beautifully
    simple result -- this is the classic "gambler's ruin" formula).
    For a biased game, the formula involves the odds ratio q/p raised to
    powers of the capital levels.
    """
    if p_win == 0.5:
        return start_capital / target
    q_over_p = (1 - p_win) / p_win
    numerator = 1 - q_over_p ** start_capital
    denominator = 1 - q_over_p ** target
    return numerator / denominator


def simulate_gamblers_ruin(start_capital: int, target: int, p_win: float,
                            num_trials: int, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    successes = 0
    for _ in range(num_trials):
        capital = start_capital
        while 0 < capital < target:
            capital += 1 if rng.random() < p_win else -1
        if capital == target:
            successes += 1
    return successes / num_trials


# ---------------------------------------------------------------------------
# 4. EXPECTED WAITING TIME FOR A "6" ON A FAIR DIE
# ---------------------------------------------------------------------------
def expected_waiting_time_analytical(p_success: float) -> float:
    """
    A geometric distribution result: if each independent trial succeeds
    with probability p, the EXPECTED number of trials until the first
    success is simply 1/p. (For a fair die and "rolling a 6", p=1/6, so
    the expected wait is 6 rolls.)
    """
    return 1 / p_success


def simulate_waiting_time(p_success: float, num_trials: int, seed: int = 0) -> float:
    rng = np.random.default_rng(seed)
    total = 0
    for _ in range(num_trials):
        rolls = 0
        while True:
            rolls += 1
            if rng.random() < p_success:
                break
        total += rolls
    return total / num_trials


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER: THE DRILL
# ---------------------------------------------------------------------------
def run_drill(num_trials: int = 100_000):
    print("=== QUANT INTERVIEW BRAINTEASER DRILL ===")
    print("(try to solve each one yourself BEFORE reading the analytical answer)\n")

    print("--- 1. Monty Hall Problem ---")
    analytical = monty_hall_analytical()
    stay_sim = monty_hall_simulate(num_trials, switch=False)
    switch_sim = monty_hall_simulate(num_trials, switch=True)
    print(f"  Analytical: stay={analytical['stay_win_prob']:.4f}, "
          f"switch={analytical['switch_win_prob']:.4f}")
    print(f"  Simulated:  stay={stay_sim:.4f}, switch={switch_sim:.4f}")

    print("\n--- 2. Expected flips to get HH ---")
    analytical_hh = expected_flips_to_hh_analytical()
    simulated_hh = simulate_flips_to_hh(num_trials // 5)  # slower loop, fewer trials
    print(f"  Analytical: {analytical_hh:.4f}")
    print(f"  Simulated:  {simulated_hh:.4f}")

    print("\n--- 3. Gambler's ruin (start=$50, target=$100, fair game) ---")
    analytical_ruin = gamblers_ruin_analytical(50, 100, p_win=0.5)
    simulated_ruin = simulate_gamblers_ruin(50, 100, 0.5, num_trials // 10)
    print(f"  Analytical P(reach target before ruin): {analytical_ruin:.4f}")
    print(f"  Simulated:                              {simulated_ruin:.4f}")

    print("\n--- 3b. Gambler's ruin with a slight edge (p_win=0.51) ---")
    analytical_edge = gamblers_ruin_analytical(50, 100, p_win=0.51)
    simulated_edge = simulate_gamblers_ruin(50, 100, 0.51, num_trials // 10)
    print(f"  Analytical: {analytical_edge:.4f}")
    print(f"  Simulated:  {simulated_edge:.4f}")
    print("  (notice how much a tiny 1% edge changes the odds -- the whole")
    print("   point of why market makers care about even a small statistical edge)")

    print("\n--- 4. Expected rolls until a 6 appears ---")
    analytical_wait = expected_waiting_time_analytical(1 / 6)
    simulated_wait = simulate_waiting_time(1 / 6, num_trials)
    print(f"  Analytical: {analytical_wait:.4f}")
    print(f"  Simulated:  {simulated_wait:.4f}")


if __name__ == "__main__":
    run_drill()
