"""
QUANT BEGINNINGS - CAPSTONE
=============================
Final, "more complex" program that summarizes the entire journey from
QuantBeginnings_01 through _06 in one runnable backtest:

  _01 -> variables, operators, control flow, functions, core OOP
         (classes, encapsulation, abstraction, inheritance, polymorphism,
          constructors, this/super)
  _02 -> strings, comprehensions, custom exceptions, file/try-except flow
  _03 -> *args/**kwargs, closures, decorators, generators, iterators, recursion
  _04 -> static/class methods, properties, operator overloading, mixins,
         Enum, dataclasses
  _05 -> Singleton, Factory, Observer, Strategy patterns, threading,
         custom context managers
  _06 -> numpy, statistics, regex, datetime, logging, type hints, unit tests

Everything lives in the `quant_capstone` PACKAGE (modules) instead of one
big file -- the final lesson: real quant systems are organized, not
monolithic.
"""

import logging
import random

from quant_capstone.instruments import Account
from quant_capstone.patterns import MomentumStrategy, MeanReversionStrategy
from quant_capstone.engine import BacktestEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)


def main():
    random.seed(42)  # reproducible "market" for the demo

    print("=== QUANT BEGINNINGS CAPSTONE: mini backtest engine ===\n")

    account = Account(owner="Adrian", starting_cash=50_000)

    print("--- Run 1: Momentum strategy ---")
    engine_momentum = BacktestEngine(
        ticker="JSQ",
        account=account,
        strategy=MomentumStrategy(),
        max_position_notional=5_000,
    )
    engine_momentum.run(num_ticks=15, start_price=100.0)
    summary = engine_momentum.summary()
    print(f"\nMomentum summary: {summary}\n")

    print("--- Run 2: Mean-reversion strategy (fresh account) ---")
    account2 = Account(owner="Adrian", starting_cash=50_000)
    engine_mr = BacktestEngine(
        ticker="HRT",
        account=account2,
        strategy=MeanReversionStrategy(),
        max_position_notional=5_000,
    )
    engine_mr.run(num_ticks=15, start_price=45.0)
    summary_mr = engine_mr.summary()
    print(f"\nMean-reversion summary: {summary_mr}")


if __name__ == "__main__":
    main()
