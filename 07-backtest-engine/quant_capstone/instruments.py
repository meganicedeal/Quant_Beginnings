"""
instruments.py
---------------
From QuantBeginnings_01 & _04: ABSTRACTION (ABC), INHERITANCE, runtime
POLYMORPHISM (overridden price()), ENCAPSULATION (private cash balance
with getter/setter via @property) and OPERATOR OVERLOADING (dunder
methods on Money) -- the full core-OOP toolkit, reused here rather than
rewritten, exactly like a real codebase would import a shared module.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from .enums import OrderSide, OrderStatus


# ---------------------------------------------------------------------------
# ABSTRACTION + INHERITANCE + POLYMORPHISM
# ---------------------------------------------------------------------------
class FinancialInstrument(ABC):
    """Abstract base class: cannot be instantiated, defines the contract
    every concrete instrument must fulfil (a price() method)."""

    def __init__(self, ticker: str):
        self.ticker = ticker

    @abstractmethod
    def price(self) -> float:
        raise NotImplementedError

    def describe(self) -> str:
        # Concrete method shared by every child, using price() polymorphically:
        # each subclass fills in ITS OWN price() logic underneath.
        return f"{type(self).__name__}({self.ticker}) @ {self.price():.2f}"


class Stock(FinancialInstrument):
    def __init__(self, ticker: str, market_price: float):
        super().__init__(ticker)          # 'super' -> parent constructor
        self.market_price = market_price

    def price(self) -> float:
        return self.market_price


class Option(FinancialInstrument):
    def __init__(self, ticker: str, spot: float, strike: float, volatility: float):
        super().__init__(ticker)
        self.spot = spot
        self.strike = strike
        self.volatility = volatility

    def price(self) -> float:
        intrinsic = max(self.spot - self.strike, 0)
        time_value = self.volatility * self.spot * 0.1
        return intrinsic + time_value


# ---------------------------------------------------------------------------
# OPERATOR OVERLOADING
# ---------------------------------------------------------------------------
class Money:
    """Overloads +, -, ==, <, and str() so amounts behave like numbers
    but stay currency-safe (QuantBeginnings_04)."""

    def __init__(self, amount: float, currency: str = "USD"):
        self.amount = amount
        self.currency = currency

    def __add__(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(self.amount - other.amount, self.currency)

    def __lt__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount < other.amount

    def __repr__(self) -> str:
        return f"{self.amount:,.2f} {self.currency}"

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError("Currency mismatch")


# ---------------------------------------------------------------------------
# DATACLASS
# ---------------------------------------------------------------------------
@dataclass
class Trade:
    ticker: str
    quantity: int
    price: float
    side: OrderSide
    status: OrderStatus = OrderStatus.PENDING
    tags: list = field(default_factory=list)

    @property
    def notional(self) -> float:
        return self.quantity * self.price


# ---------------------------------------------------------------------------
# ENCAPSULATION via @property (getter/setter with validation)
# ---------------------------------------------------------------------------
class Account:
    def __init__(self, owner: str, starting_cash: float):
        self.owner = owner
        self._cash = starting_cash    # "private" balance

    @property
    def cash(self) -> float:
        return self._cash

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self._cash += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0 or amount > self._cash:
            raise ValueError("Invalid withdrawal amount")
        self._cash -= amount
