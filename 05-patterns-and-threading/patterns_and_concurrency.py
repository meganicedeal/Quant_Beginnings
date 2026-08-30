"""
QUANT BEGINNINGS 05 - DESIGN PATTERNS & CONCURRENCY FOR A QUANT SYSTEM
=========================================================================
Building on the OOP foundation from _01/_04, this file introduces classic
SOFTWARE DESIGN PATTERNS (Singleton, Factory, Observer, Strategy) and a
first taste of CONCURRENCY (threading) -- all through the lens of a
simplified trading system, because these patterns show up constantly in
real quant infrastructure (market data caches, order routers, pluggable
alpha strategies, parallel data feeds).
"""

import threading
import time
import random


# ---------------------------------------------------------------------------
# 1. SINGLETON PATTERN
# ---------------------------------------------------------------------------
# Guarantees only ONE instance of a class ever exists. Perfect for a
# market-data cache: every part of the system should share the exact same
# in-memory price cache, not a fresh copy each time.
class MarketDataCache:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        # __new__ runs BEFORE __init__ and controls object creation itself
        # -- this is where the "only one instance" rule gets enforced.
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._prices = {}
        return cls._instance

    def set_price(self, ticker, price):
        self._prices[ticker] = price

    def get_price(self, ticker):
        return self._prices.get(ticker)


# ---------------------------------------------------------------------------
# 2. FACTORY PATTERN
# ---------------------------------------------------------------------------
# Centralizes the "which class do I instantiate?" decision, so the rest of
# the code just asks the factory for an instrument by type, without
# needing to know every concrete class that exists.
class Instrument:
    def __init__(self, ticker):
        self.ticker = ticker

    def describe(self):
        return f"{type(self).__name__}({self.ticker})"


class EquityInstrument(Instrument):
    pass


class FutureInstrument(Instrument):
    def __init__(self, ticker, expiry):
        super().__init__(ticker)
        self.expiry = expiry

    def describe(self):
        return f"{type(self).__name__}({self.ticker}, exp={self.expiry})"


class InstrumentFactory:
    @staticmethod
    def create(kind: str, **kwargs):
        if kind == "equity":
            return EquityInstrument(kwargs["ticker"])
        elif kind == "future":
            return FutureInstrument(kwargs["ticker"], kwargs["expiry"])
        else:
            raise ValueError(f"Unknown instrument kind: {kind}")


# ---------------------------------------------------------------------------
# 3. OBSERVER PATTERN
# ---------------------------------------------------------------------------
# A price feed (the "subject") notifies every subscribed "observer"
# automatically whenever a new price arrives -- exactly how a real market
# data bus fans out ticks to many independent consumers (risk, execution,
# a dashboard) without those consumers needing to poll for updates.
class PriceFeed:
    def __init__(self):
        self._subscribers = []

    def subscribe(self, callback):
        self._subscribers.append(callback)

    def publish(self, ticker, price):
        for callback in self._subscribers:
            callback(ticker, price)


def risk_monitor(ticker, price):
    print(f"  [RISK]  saw {ticker} @ {price}")


def dashboard_updater(ticker, price):
    print(f"  [DASH]  updating chart for {ticker} -> {price}")


# ---------------------------------------------------------------------------
# 4. STRATEGY PATTERN
# ---------------------------------------------------------------------------
# Interchangeable trading strategies that all share the same interface
# (decide()), so a TradingBot can swap strategies at runtime without any
# `if strategy == "momentum"` branching logic scattered everywhere.
class Strategy:
    def decide(self, price_history):
        raise NotImplementedError


class MomentumStrategy(Strategy):
    def decide(self, price_history):
        if len(price_history) < 2:
            return "HOLD"
        return "BUY" if price_history[-1] > price_history[-2] else "SELL"


class MeanReversionStrategy(Strategy):
    def decide(self, price_history):
        if len(price_history) < 3:
            return "HOLD"
        avg = sum(price_history[-3:]) / 3
        current = price_history[-1]
        if current < avg * 0.98:
            return "BUY"    # price dipped below average -> expect it to revert up
        elif current > avg * 1.02:
            return "SELL"   # price spiked above average -> expect it to revert down
        return "HOLD"


class TradingBot:
    def __init__(self, strategy: Strategy):
        self.strategy = strategy   # the bot HAS-A strategy (composition, not inheritance)

    def set_strategy(self, strategy: Strategy):
        self.strategy = strategy   # swap the algorithm at runtime

    def act(self, price_history):
        return self.strategy.decide(price_history)


# ---------------------------------------------------------------------------
# 5. CUSTOM CONTEXT MANAGER (__enter__ / __exit__)
# ---------------------------------------------------------------------------
class TradingSession:
    """
    Lets us write 'with TradingSession(desk) as session:' and guarantees
    the session is always properly closed, even if an error happens
    inside the block -- the class-based version of the 'with open(...)'
    pattern from QuantBeginnings_02.
    """
    def __init__(self, desk_name):
        self.desk_name = desk_name

    def __enter__(self):
        print(f"  Opening trading session for '{self.desk_name}' desk")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        print(f"  Closing trading session for '{self.desk_name}' desk")
        return False  # don't suppress exceptions


# ---------------------------------------------------------------------------
# 6. CONCURRENCY (threading)
# ---------------------------------------------------------------------------
def simulate_feed(ticker, cache: MarketDataCache, ticks=3):
    """Each call to this function will run on its OWN thread, simulating
    several exchanges pushing prices into the shared cache at once."""
    for _ in range(ticks):
        price = round(random.uniform(50, 500), 2)
        cache.set_price(ticker, price)
        time.sleep(0.05)


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_05: Design Patterns & Concurrency ===\n")

    # Singleton
    print("--- Singleton MarketDataCache ---")
    cache_a = MarketDataCache()
    cache_b = MarketDataCache()
    cache_a.set_price("JSQ", 182.35)
    print(f"cache_a is cache_b: {cache_a is cache_b}")           # True -> same object
    print(f"Read from cache_b: {cache_b.get_price('JSQ')}")      # sees cache_a's write

    # Factory
    print("\n--- Factory-created instruments ---")
    equity = InstrumentFactory.create("equity", ticker="HRT")
    future = InstrumentFactory.create("future", ticker="ES", expiry="2026-12-19")
    print(f"  {equity.describe()}")
    print(f"  {future.describe()}")

    # Observer
    print("\n--- Observer pattern: price feed fan-out ---")
    feed = PriceFeed()
    feed.subscribe(risk_monitor)
    feed.subscribe(dashboard_updater)
    feed.publish("XTX", 301.75)

    # Strategy
    print("\n--- Strategy pattern: swappable trading algorithms ---")
    history = [100, 101, 99, 96, 95]
    bot = TradingBot(MomentumStrategy())
    print(f"  Momentum decision: {bot.act(history)}")
    bot.set_strategy(MeanReversionStrategy())
    print(f"  Mean-reversion decision: {bot.act(history)}")

    # Custom context manager
    print("\n--- Custom context manager ---")
    with TradingSession("stat-arb") as session:
        print(f"  trading inside session for {session.desk_name}...")

    # Concurrency
    print("\n--- Threaded simulated feeds writing to the singleton cache ---")
    shared_cache = MarketDataCache()
    threads = [
        threading.Thread(target=simulate_feed, args=("JSQ", shared_cache)),
        threading.Thread(target=simulate_feed, args=("DRW", shared_cache)),
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()  # wait for both threads to finish before continuing
    print(f"  Final JSQ price from cache: {shared_cache.get_price('JSQ')}")
    print(f"  Final DRW price from cache: {shared_cache.get_price('DRW')}")


if __name__ == "__main__":
    run_demo()
