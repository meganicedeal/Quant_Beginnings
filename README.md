# Quant Beginnings

Everything I can build around quant development.

Fifteen small Python projects for learning quantitative finance, from the basics of Python to option pricing and portfolio optimization.

The prices and data in the examples are for learning only and are not investment advice.

## Start here

- [07 Backtest engine](07-backtest-engine) brings together projects 01 to 06.
- [15 Math and statistics capstone](15-math-stats-capstone) brings together projects 08 to 14.

## Part 1: Python for trading systems

| # | Project | Topics |
|---|---|---|
| 01 | [Quant desk simulator](01-quant-desk-simulator) | Python basics, object-oriented programming |
| 02 | [Market data toolkit](02-market-data-toolkit) | Strings, comprehensions, exceptions, file input and output |
| 03 | [Streaming tick engine](03-streaming-tick-engine) | Closures, decorators, generators, iterators, recursion |
| 04 | [Trading desk with advanced OOP](04-advanced-oop-desk) | Properties, operator overloading, mixins, enums, dataclasses |
| 05 | [Design patterns and threading](05-patterns-and-threading) | Singleton, Factory, Observer, Strategy, threads |
| 06 | [Risk engine](06-risk-engine) | NumPy, statistics, regular expressions, logging, unit tests |
| 07 | [Backtest engine](07-backtest-engine) | Capstone for projects 01 to 06 |

## Part 2: Math and statistics

| # | Project | Topics |
|---|---|---|
| 08 | [Probability foundations](08-probability-foundations) | Combinatorics, Bayes' theorem, expected value |
| 09 | [Statistics and linear algebra](09-statistics-and-linear-algebra) | Vectors, matrices, covariance, portfolio math |
| 10 | [Distributions and the CLT](10-distributions-and-clt) | Binomial, Poisson, normal, log-normal, Central Limit Theorem |
| 11 | [Regression and CAPM](11-regression-and-capm) | Correlation, linear regression, beta |
| 12 | [Calculus and Greeks](12-calculus-and-greeks) | Differentiation, option Greeks, Taylor series, implied volatility |
| 13 | [Time series](13-time-series) | Random walk, autocorrelation, moving averages, AR(1) |
| 14 | [Monte Carlo methods](14-monte-carlo-methods) | Geometric Brownian motion, option pricing, variance reduction |
| 15 | [Math and statistics capstone](15-math-stats-capstone) | Capstone for projects 08 to 14 |

## Run a project

You need Python 3.

```bash
pip install -r requirements.txt
cd 07-backtest-engine
python main.py
```

Projects 07 and 15 start with `main.py`. Each of the others has a single Python file to run.

These projects were first published as separate repositories, `QuantBeginnings_01` to `QuantBeginnings_15`. Their original commits are kept here.
