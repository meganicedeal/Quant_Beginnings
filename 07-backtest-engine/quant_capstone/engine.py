"""
engine.py
---------
The heart of the capstone. Ties together instruments, risk, patterns and
exceptions into one BacktestEngine, while introducing the remaining
concepts from QuantBeginnings_02/_03/_05 that hadn't been reused yet:
GENERATORS (tick streaming), a custom CONTEXT MANAGER (trading session),
comprehensions + lambda (book analytics), and full try/except handling.
"""

from __future__ import annotations

import random
import logging

from .enums import OrderSide, OrderStatus
from .exceptions import RiskLimitBreachedError, InsufficientFundsError
from .instruments import Trade, Account, Money
from .risk import daily_returns, annualized_volatility, sharpe_ratio, value_at_risk
from .patterns import MarketDataCache, PriceFeed, MomentumStrategy, MeanReversionStrategy

logger = logging.getLogger("quant_capstone.engine")


# ---------------------------------------------------------------------------
# GENERATOR: simulated tick stream (QuantBeginnings_03)
# ---------------------------------------------------------------------------
def tick_stream(ticker: str, start_price: float, num_ticks: int):
    price = start_price
    for i in range(num_ticks):
        price += random.uniform(-2, 2)
        yield round(price, 2)


# ---------------------------------------------------------------------------
# CUSTOM CONTEXT MANAGER: trading session (QuantBeginnings_05)
# ---------------------------------------------------------------------------
class TradingSession:
    def __init__(self, desk_name: str):
        self.desk_name = desk_name

    def __enter__(self):
        logger.info("Opening trading session for '%s' desk", self.desk_name)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        logger.info("Closing trading session for '%s' desk", self.desk_name)
        return False


# ---------------------------------------------------------------------------
# THE BACKTEST ENGINE ITSELF
# ---------------------------------------------------------------------------
class BacktestEngine:
    """
    Runs a tiny end-to-end backtest for one ticker:
    1. streams simulated ticks (generator)
    2. feeds them through the Observer-based PriceFeed
    3. asks a Strategy for a decision on every tick
    4. executes trades against an Account, enforcing risk limits
    5. computes final risk metrics on the realized price path
    """

    def __init__(self, ticker: str, account: Account, strategy, max_position_notional: float):
        self.ticker = ticker
        self.account = account
        self.strategy = strategy
        self.max_position_notional = max_position_notional
        self.cache = MarketDataCache()
        self.feed = PriceFeed()
        self.price_history: list[float] = []
        self.trades: list[Trade] = []

        self.feed.subscribe(self._on_price)

    def _on_price(self, ticker: str, price: float) -> None:
        # Observer callback: keep local history + update the shared cache.
        self.price_history.append(price)
        self.cache.set_price(ticker, price)

    def _execute(self, side: OrderSide, price: float, quantity: int = 10) -> None:
        notional = price * quantity
        try:
            if notional > self.max_position_notional:
                raise RiskLimitBreachedError(
                    f"Trade notional {notional:.2f} exceeds limit {self.max_position_notional:.2f}"
                )
            cost = Money(notional)
            if side is OrderSide.BUY and cost.amount > self.account.cash:
                raise InsufficientFundsError(f"Not enough cash for {cost}")

            if side is OrderSide.BUY:
                self.account.withdraw(notional)
            else:
                self.account.deposit(notional)

            trade = Trade(self.ticker, quantity, price, side, status=OrderStatus.FILLED)
            self.trades.append(trade)
            logger.info("FILLED %s %d %s @ %.2f", side.name, quantity, self.ticker, price)

        except (RiskLimitBreachedError, InsufficientFundsError) as e:
            logger.warning("Trade rejected: %s", e)

    def run(self, num_ticks: int = 15, start_price: float = 100.0) -> None:
        with TradingSession(desk_name="capstone-demo"):
            for price in tick_stream(self.ticker, start_price, num_ticks):
                self.feed.publish(self.ticker, price)
                decision = self.strategy.decide(self.price_history)
                if decision == "BUY":
                    self._execute(OrderSide.BUY, price)
                elif decision == "SELL":
                    self._execute(OrderSide.SELL, price)

    def summary(self) -> dict:
        # comprehensions + lambda (QuantBeginnings_02/_03) for quick analytics
        buys = [t for t in self.trades if t.side is OrderSide.BUY]
        sells = [t for t in self.trades if t.side is OrderSide.SELL]
        biggest_trade = max(self.trades, key=lambda t: t.notional, default=None)

        returns = daily_returns(self.price_history) if len(self.price_history) > 1 else None
        risk_report = {}
        if returns is not None and len(returns) > 0:
            risk_report = {
                "annualized_volatility": annualized_volatility(returns),
                "sharpe_ratio": sharpe_ratio(returns),
                "value_at_risk_95": value_at_risk(self.max_position_notional, returns),
            }

        return {
            "num_buys": len(buys),
            "num_sells": len(sells),
            "biggest_trade": biggest_trade,
            "final_cash": self.account.cash,
            "risk": risk_report,
        }
