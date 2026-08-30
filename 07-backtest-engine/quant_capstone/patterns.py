"""
patterns.py
-----------
From QuantBeginnings_05: Singleton, Factory, Observer and Strategy design
patterns, reused here to wire the backtest engine together cleanly.
"""

from __future__ import annotations

import threading

from .instruments import Stock, Option


# ---------------------------------------------------------------------------
# SINGLETON
# ---------------------------------------------------------------------------
class MarketDataCache:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._prices = {}
        return cls._instance

    def set_price(self, ticker: str, price: float) -> None:
        self._prices[ticker] = price

    def get_price(self, ticker: str):
        return self._prices.get(ticker)


# ---------------------------------------------------------------------------
# FACTORY
# ---------------------------------------------------------------------------
class InstrumentFactory:
    @staticmethod
    def create(kind: str, **kwargs):
        if kind == "stock":
            return Stock(kwargs["ticker"], kwargs["market_price"])
        elif kind == "option":
            return Option(kwargs["ticker"], kwargs["spot"], kwargs["strike"], kwargs["volatility"])
        raise ValueError(f"Unknown instrument kind: {kind}")


# ---------------------------------------------------------------------------
# OBSERVER
# ---------------------------------------------------------------------------
class PriceFeed:
    def __init__(self):
        self._subscribers = []

    def subscribe(self, callback) -> None:
        self._subscribers.append(callback)

    def publish(self, ticker: str, price: float) -> None:
        for callback in self._subscribers:
            callback(ticker, price)


# ---------------------------------------------------------------------------
# STRATEGY
# ---------------------------------------------------------------------------
class Strategy:
    def decide(self, price_history: list[float]) -> str:
        raise NotImplementedError


class MomentumStrategy(Strategy):
    def decide(self, price_history: list[float]) -> str:
        if len(price_history) < 2:
            return "HOLD"
        return "BUY" if price_history[-1] > price_history[-2] else "SELL"


class MeanReversionStrategy(Strategy):
    def decide(self, price_history: list[float]) -> str:
        if len(price_history) < 3:
            return "HOLD"
        avg = sum(price_history[-3:]) / 3
        current = price_history[-1]
        if current < avg * 0.98:
            return "BUY"
        elif current > avg * 1.02:
            return "SELL"
        return "HOLD"
