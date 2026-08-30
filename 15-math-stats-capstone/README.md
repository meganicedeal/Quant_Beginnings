# QuantBeginnings 15 — Math & Stats Capstone

Summarizes `QuantBeginnings_08` through `_14` into one practical toolkit
and interview-prep drill.

## Structure

```
quant_math_toolkit/
    probability.py    # combinatorics, Bayes' theorem                 (QB_08)
    statistics.py      # descriptive stats, correlation, CAPM beta     (QB_09 / QB_11)
    linalg.py          # Markowitz portfolio optimization              (QB_09)
    calculus.py         # Black-Scholes pricing + analytical Greeks     (QB_12)
    montecarlo.py        # GBM simulation + Monte Carlo option pricing   (QB_10 / QB_14)
    brainteasers.py       # classic quant-interview probability puzzles,
                          # solved analytically AND verified by simulation
main.py                  # full report tying everything together
requirements.txt
```

## Run it

```bash
pip install -r requirements.txt
python main.py
```

## The part built to help the most: `brainteasers.py`

Run it on its own any time as a standalone practice drill:

```bash
python -m quant_math_toolkit.brainteasers
```

It covers Monty Hall, expected flips to get "HH", gambler's ruin (fair
and with an edge), and geometric waiting times -- the exact style of
probability puzzle asked in quant trading/research interviews. Each
answer is given two ways: the analytical formula (what to say out loud
in an interview) and a Monte Carlo simulation that converges to the
same number, so you can check your own reasoning without an
interviewer in the room.

## What the full report covers

1. Descriptive statistics + CAPM beta for a small simulated asset universe
2. Markowitz minimum-variance and maximum-Sharpe (tangency) portfolios,
   solved with closed-form matrix algebra
3. Black-Scholes option pricing with all four core Greeks
4. Monte Carlo option pricing cross-checked against the closed-form price
5. The interview brainteaser drill
