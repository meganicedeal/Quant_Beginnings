# Quant Beginnings

Everything I can build around quant development.

This is a series of fifteen small Python projects. The first half builds the programming skills behind a trading system, and the second half covers the math and statistics used to price options, measure risk and build portfolios. Each half ends with a larger project that brings everything together.

All prices and trades are made up for learning. Nothing here is investment advice.

## Contents

**Part 1: Python for trading systems**

1. [Quant desk simulator](#01-quant-desk-simulator)
2. [Market data toolkit](#02-market-data-toolkit)
3. [Streaming tick engine](#03-streaming-tick-engine)
4. [Trading desk with advanced OOP](#04-trading-desk-with-advanced-oop)
5. [Design patterns and threading](#05-design-patterns-and-threading)
6. [Risk engine](#06-risk-engine)
7. [Backtest engine (capstone)](#07-backtest-engine-capstone)

**Part 2: Math and statistics**

8. [Probability foundations](#08-probability-foundations)
9. [Statistics and linear algebra](#09-statistics-and-linear-algebra)
10. [Distributions and the Central Limit Theorem](#10-distributions-and-the-central-limit-theorem)
11. [Regression and CAPM beta](#11-regression-and-capm-beta)
12. [Calculus and the Greeks](#12-calculus-and-the-greeks)
13. [Time series](#13-time-series)
14. [Monte Carlo methods](#14-monte-carlo-methods)
15. [Math and statistics toolkit (capstone)](#15-math-and-statistics-toolkit-capstone)

## Part 1: Python for trading systems

### 01 Quant desk simulator

A quant-themed Python program that covers the basics of the language and object-oriented programming. It runs a small trading desk: it reads trades, turns price moves into buy or sell signals, and sorts and filters a book of positions. Stocks and options share one interface but calculate their prices differently, and a risk calculator estimates Value at Risk for 1 and 10 days.

[Open project 01](01-quant-desk-simulator)

### 02 Market data toolkit

Strings, comprehensions, exception handling and file input and output, applied to market data. Real data is messy, so this project loads prices from a CSV file and checks every row. Invalid tickers, negative prices and text in the wrong place are skipped with a clear reason, and the clean rows become a formatted report. It also checks that the file is recent enough to trust.

[Open project 02](02-market-data-toolkit)

### 03 Streaming tick engine

Flexible function arguments, closures, decorators, generators, iterators and recursion, used to build a small engine that streams prices one tick at a time. A closure keeps a moving average up to date, and a decorator retries a price feed when it drops. There is also a first option pricer, a binomial tree written with recursion.

[Open project 03](03-streaming-tick-engine)

### 04 Trading desk with advanced OOP

Static and class methods, properties, operator overloading, mixins, enums and dataclasses for a trading desk. Trades are dataclasses with a fixed set of sides and statuses, and a risk limit refuses a leverage value that makes no sense. A `Money` class can be added, subtracted and compared like a number, but it checks that both amounts are in the same currency.

[Open project 04](04-advanced-oop-desk)

### 05 Design patterns and threading

The Singleton, Factory, Observer and Strategy patterns plus threading, applied to a trading system. One shared cache holds the latest prices, and a factory creates stocks and futures. Each new price is sent to both a risk monitor and a dashboard. The trading bot can switch between momentum and mean-reversion strategies while it runs, and several simulated price feeds update the cache at the same time.

[Open project 05](05-patterns-and-threading)

### 06 Risk engine

NumPy, statistics, regular expressions, dates, logging, type hints and unit tests for a risk engine. It calculates daily returns, annualized volatility, the Sharpe ratio and correlations. It also reads trade confirmations written as plain text and works out whether the market is open. Six unit tests check the calculations, the text parsing and the market hours.

[Open project 06](06-risk-engine)

### 07 Backtest engine (capstone)

A small backtesting engine that brings projects 01 to 06 together. It is organized as a package with separate modules for instruments, risk, design patterns, errors and the engine itself. It runs a momentum strategy and a mean-reversion strategy on simulated prices, rejects trades that break a size or cash limit, and ends with a summary of the trades and the price risk.

[Open project 07](07-backtest-engine)

## Part 2: Math and statistics

### 08 Probability foundations

Combinatorics, Bayes' theorem and expected value, checked with Monte Carlo simulation. It calculates the chance of being dealt four of a kind and the fair value of a dice game, then plays them thousands of times to confirm the answers. One example shows why base rates matter: a trading signal that looks 90% accurate is right only about 32% of the time it fires.

[Open project 08](08-probability-foundations)

### 09 Statistics and linear algebra

Descriptive statistics and linear algebra for portfolio math. The mean, standard deviation, skewness, kurtosis and percentiles are written from scratch, and the main ones are compared with NumPy. Vectors and matrices then turn into something practical: portfolio return is a dot product, and portfolio risk comes from the covariance matrix.

[Open project 09](09-statistics-and-linear-algebra)

### 10 Distributions and the Central Limit Theorem

The uniform, binomial, Poisson, normal and log-normal distributions, each tied to a trading question. How likely are 15 winning trades out of 20? How often will a day lose more than 3%? The last part adds up 1, 5 and then 30 dice to show the Central Limit Theorem at work, as the totals move closer to a normal distribution.

[Open project 10](10-distributions-and-clt)

### 11 Regression and CAPM beta

Correlation and linear regression built from scratch, then used to estimate CAPM beta, which measures how strongly a stock moves with the market. The regression is solved twice, with the standard formulas and with matrix algebra, and both give the same result. Two simulated stocks show the difference between an aggressive one (beta of about 1.5) and a defensive one (about 0.6).

[Open project 11](11-regression-and-capm)

### 12 Calculus and the Greeks

Numerical differentiation, option Greeks, Taylor series, and gradient descent to find implied volatility. The Greeks measure how an option's price reacts to changes in the market. Here they are calculated both numerically and with the Black-Scholes formulas, and the results match. A Taylor series then estimates the new option price after a move in the stock, and gradient descent works backwards from a market price to its volatility.

[Open project 12](12-calculus-and-greeks)

### 13 Time series

Random walks, autocorrelation, stationarity, moving averages and the AR(1) model. This project asks whether the past helps to predict the future. In a random walk it barely does, because each step is independent of the last. In an AR(1) process it does, and the code recovers a value close to the one used to create the data (0.61 against 0.60).

[Open project 13](13-time-series)

### 14 Monte Carlo methods

The law of large numbers, simulated stock prices, option pricing and variance reduction. It starts by estimating pi with random points, then simulates prices with geometric Brownian motion. Pricing an option from up to one million simulations gets closer and closer to the exact Black-Scholes answer. Antithetic variates then reach a similar accuracy with half the random draws.

[Open project 14](14-monte-carlo-methods)

### 15 Math and statistics toolkit (capstone)

A toolkit that brings projects 08 to 14 together, with an interview practice drill. The report covers descriptive statistics, CAPM beta, Markowitz portfolio optimization, Black-Scholes prices with Greeks, and a Monte Carlo cross-check. The drill solves classic puzzles such as Monty Hall and gambler's ruin, first with math and then by simulation, so each answer can be verified.

[Open project 15](15-math-stats-capstone)

## Run a project

You need Python 3.

```bash
pip install -r requirements.txt
cd 07-backtest-engine
python main.py
```

Projects 07 and 15 start with `main.py`. Each of the others has a single Python file to run.

These projects were first published as separate repositories, `QuantBeginnings_01` to `QuantBeginnings_15`. Their original commits are kept here.
