"""
QUANT DESK SIMULATOR
=====================
A small trading-desk simulator built specifically to walk through every
concept covered in the "Python Full Handbook" + "OOP" notebook pages:

  Chapter 1 -> Intro, Variables & Data Types, Operators, Control Flow,
               Type Casting & User Input
  Chapter 2 -> Functions, Lambda, Return Statement, Types of Functions,
               Best Practices
  OOP set   -> Classes & Objects, Encapsulation, Abstraction, Inheritance,
               Polymorphism (Overloading/Overriding), Constructors &
               Destructors, this/super (self/super() in Python)

Every section below is labelled with the page it corresponds to.
"""

from abc import ABC, abstractmethod
import random

# ---------------------------------------------------------------------------
# PAGE 1/6 - INTRODUCTION TO PYTHON
# ---------------------------------------------------------------------------
# Python is high-level, interpreted, easy to read -> perfect for quickly
# prototyping trading/quant ideas before dropping into a faster language.
print("=== Quant Desk Simulator booting up ===")


# ---------------------------------------------------------------------------
# PAGE 2/6 - VARIABLES AND DATA TYPES
# ---------------------------------------------------------------------------
# No need to declare a type in Python -> the interpreter infers it.
ticker = "JSQ"          # str
share_price = 182.35    # float
shares_held = 500       # int
market_open = True      # bool
watchlist = ["JSQ", "DRW", "HRT", "TWO_SIGMA"]   # list -> ordered, changeable
risk_limits = (0.02, 0.05)                       # tuple -> ordered, unchangeable
desk_config = {"desk": "stat-arb", "leverage": 3}  # dict -> key/value pairs
unique_strategies = {"mean_reversion", "momentum", "mean_reversion"}  # set -> unique items

print(f"\nTicker: {ticker} ({type(ticker).__name__})")
print(f"Price: {share_price} ({type(share_price).__name__})")
print(f"Unique strategies (duplicates auto-removed by set): {unique_strategies}")


# ---------------------------------------------------------------------------
# PAGE 3/6 - OPERATORS IN PYTHON
# ---------------------------------------------------------------------------
def show_operators_demo(price, prev_price):
    """Arithmetic, comparison and logical operators used on real market data."""
    pnl = price - prev_price                       # arithmetic: subtraction
    pnl_pct = (pnl / prev_price) * 100              # arithmetic: division
    is_up = price > prev_price                      # comparison operator
    is_flat = price == prev_price                   # comparison operator
    within_limits = (abs(pnl_pct) <= 5) and market_open  # logical AND
    print(f"\nPnL: {pnl:.2f} ({pnl_pct:.2f}%) | up={is_up} | flat={is_flat} "
          f"| within_limits={within_limits}")
    return pnl_pct


# ---------------------------------------------------------------------------
# PAGE 4/6 - CONTROL FLOW STATEMENTS (if / elif / else, nested if)
# ---------------------------------------------------------------------------
def signal_from_move(pnl_pct):
    """if-elif-else ladder, exactly like the 'Grade: A/B/C/F' example."""
    if pnl_pct >= 3:
        return "STRONG BUY"
    elif pnl_pct >= 1:
        return "BUY"
    elif pnl_pct > -1:
        return "HOLD"
    elif pnl_pct > -3:
        return "SELL"
    else:
        return "STRONG SELL"


# ---------------------------------------------------------------------------
# PAGE 5/6 - TYPE CASTING AND USER INPUT
# ---------------------------------------------------------------------------
def parse_trade_input(raw_qty: str, raw_price: str):
    """
    input() always returns a string -> explicit casting is required
    (int(), float()) exactly like the handbook's practice examples.
    """
    qty = int(raw_qty)        # explicit casting: str -> int
    price = float(raw_price)  # explicit casting: str -> float
    notional = qty * price    # implicit casting: int + float -> float
    return qty, price, notional


# ---------------------------------------------------------------------------
# PAGE 6/6 & 9/6 - FUNCTIONS (no params / with params / with return value)
# ---------------------------------------------------------------------------
def greet_trader():                 # Example 1: no parameters
    print("\nWelcome back to the desk!")


def log_trade(ticker, qty):         # Example 2: with parameters, no return
    print(f"LOG: traded {qty} shares of {ticker}")


def notional_value(qty, price):     # Example 3: with return value
    return qty * price              # PAGE 8/6 - the return statement


def check_direction(pnl):           # PAGE 8/6 - "early return" example
    if pnl < 0:
        return "Negative"
    return "Positive"


# Built-in vs user-defined functions (PAGE 9/6): print(), len(), max(), min()
# are built-in; notional_value(), log_trade() above are user-defined.


# ---------------------------------------------------------------------------
# PAGE 7/6 - LAMBDA FUNCTIONS
# ---------------------------------------------------------------------------
# Small anonymous single-expression functions, exactly like sorted()/map()/
# filter() examples in the handbook.
positions = [("JSQ", 12000), ("DRW", -4500), ("HRT", 8700), ("TWO_SIGMA", 300)]

# sort positions by notional size (like sorting people by age)
positions_by_size = sorted(positions, key=lambda pos: abs(pos[1]), reverse=True)

# map(): double every position's notional (e.g. simulate 2x leverage)
leveraged = list(map(lambda pos: (pos[0], pos[1] * 2), positions))

# filter(): keep only long (profitable/positive) positions
longs_only = list(filter(lambda pos: pos[1] > 0, positions))

print("\nPositions sorted by size:", positions_by_size)
print("Leveraged 2x (map):", leveraged)
print("Long-only book (filter):", longs_only)


# ---------------------------------------------------------------------------
# INTRODUCTION TO OOP / CLASSES & OBJECTS
# ---------------------------------------------------------------------------
# Class = blueprint (e.g. "FinancialInstrument"), Object = the real thing
# created from it (e.g. one specific stock). Modularity, reusability,
# maintainability -> exactly the OOP benefits diagram from the notebook.

# ---------------------------------------------------------------------------
# ABSTRACTION
# ---------------------------------------------------------------------------
# We hide *how* a price/greek is computed and only expose *what* it returns.
# Using an ABC (abstract base class) = Python's version of the "Interface /
# Abstract Class (0-100% abstraction)" page.
class FinancialInstrument(ABC):
    """Abstract class: cannot be instantiated directly (like 'abstract class Shape')."""

    def __init__(self, ticker, quantity):
        # CONSTRUCTOR: same "name" role as the class, called automatically
        # on object creation, no return type -> matches the Constructors page.
        self.ticker = ticker
        self.quantity = quantity

    @abstractmethod
    def price(self):
        """Abstract method (no body) -> every child MUST implement this."""
        raise NotImplementedError

    def describe(self):
        """Concrete method shared by all children (like Shape.display())."""
        return f"{self.quantity} units of {self.ticker}, priced at {self.price():.2f}"


# ---------------------------------------------------------------------------
# ENCAPSULATION
# ---------------------------------------------------------------------------
# Private data (Python convention: leading underscore) + public getters and
# setters that validate input -> the exact "BankAccount" pattern from the
# notebook, applied here to a trading account's cash balance.
class TradingAccount:
    def __init__(self, owner, starting_cash):
        self._owner = owner
        self.__cash = starting_cash   # "private" field (name-mangled)

    def get_cash(self):               # getter
        return self.__cash

    def deposit(self, amount):        # setter with validation
        if amount > 0:
            self.__cash += amount
        else:
            print("Deposit must be positive.")

    def withdraw(self, amount):       # setter with validation
        if 0 < amount <= self.__cash:
            self.__cash -= amount
        else:
            print("Insufficient balance.")


# ---------------------------------------------------------------------------
# INHERITANCE  (IS-A relationship, "extends" -> Python's class(Parent))
# ---------------------------------------------------------------------------
class Stock(FinancialInstrument):
    """Stock IS-A FinancialInstrument (single inheritance)."""

    def __init__(self, ticker, quantity, market_price):
        # super() -> calls the parent constructor, just like super() in Java
        super().__init__(ticker, quantity)
        self.market_price = market_price

    def price(self):
        # POLYMORPHISM / METHOD OVERRIDING: Stock provides its own version
        # of the abstract price() method (runtime polymorphism).
        return self.market_price


class Option(FinancialInstrument):
    """Another child of FinancialInstrument -> hierarchical inheritance
    alongside Stock (both share the same parent)."""

    def __init__(self, ticker, quantity, spot, strike, volatility):
        super().__init__(ticker, quantity)
        self.spot = spot
        self.strike = strike
        self.volatility = volatility

    def price(self):
        # Deliberately simplified "pricing model" just to show a DIFFERENT
        # implementation of the same method name -> polymorphism in action.
        intrinsic = max(self.spot - self.strike, 0)
        time_value = self.volatility * self.spot * 0.1
        return intrinsic + time_value


# ---------------------------------------------------------------------------
# POLYMORPHISM (compile-time flavor: overloading) - simulated in Python
# ---------------------------------------------------------------------------
# Python doesn't support true method overloading (last definition wins), so
# quant codebases fake it with default/variable arguments, as noted here.
class RiskCalculator:
    def var(self, position, confidence=0.95, horizon_days=1):
        """
        One flexible method instead of several overloaded ones:
        - var(position)                     -> uses defaults
        - var(position, 0.99)                -> custom confidence
        - var(position, 0.99, 10)            -> custom confidence + horizon
        """
        z_scores = {0.95: 1.65, 0.99: 2.33}
        z = z_scores.get(confidence, 1.65)
        daily_vol = 0.02
        return position * z * daily_vol * (horizon_days ** 0.5)


# ---------------------------------------------------------------------------
# THIS & SUPER  ->  Python's "self" and "super()"
# ---------------------------------------------------------------------------
# self   == 'this'  in the notebook: refers to the current object.
# super() == 'super' in the notebook: refers to the immediate parent object.
# Both are already used above in Stock.__init__ / Option.__init__.


# ---------------------------------------------------------------------------
# DESTRUCTORS
# ---------------------------------------------------------------------------
class MarketDataFeed:
    def __init__(self, source):
        self.source = source
        print(f"Connecting to feed: {source}")

    def __del__(self):
        # Python's closest equivalent to a destructor (~ClassName in the
        # notebook). Called when the object is garbage-collected.
        print(f"Feed to {self.source} closed (destructor called).")


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    greet_trader()

    # --- variables / operators / control flow ---
    pnl_pct = show_operators_demo(share_price, 178.10)
    print("Signal:", signal_from_move(pnl_pct))

    # --- type casting / simulated user input (hardcoded instead of input()) ---
    qty, price, notional = parse_trade_input("100", "45.5")
    print(f"\nParsed trade -> qty={qty} price={price} notional={notional}")
    log_trade("HRT", qty)
    print("Notional via function:", notional_value(qty, price))
    print("Direction check:", check_direction(-250))

    # --- OOP: abstraction + inheritance + polymorphism ---
    book = [
        Stock("JSQ", 500, 182.35),
        Option("HRT", 20, spot=90, strike=85, volatility=0.30),
    ]
    print("\n--- Instrument book (polymorphism: same describe(), different price()) ---")
    for instrument in book:
        print(instrument.describe())

    # --- encapsulation ---
    account = TradingAccount("Adrian", starting_cash=100_000)
    account.deposit(5_000)
    account.withdraw(2_000)
    print(f"\nAccount balance (accessed via getter only): {account.get_cash()}")

    # --- overloading simulation ---
    risk = RiskCalculator()
    print("\n1-day 95% VaR:", round(risk.var(notional), 2))
    print("10-day 99% VaR:", round(risk.var(notional, 0.99, 10), 2))

    # --- destructor ---
    feed = MarketDataFeed("NASDAQ-ITCH")
    del feed  # explicitly trigger garbage collection / __del__ for the demo


if __name__ == "__main__":
    run_demo()
