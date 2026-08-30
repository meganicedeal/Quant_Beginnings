"""
enums.py
--------
From QuantBeginnings_04: Enum gives us typo-proof, fixed sets of named
constants instead of fragile raw strings scattered across the codebase.
"""

from enum import Enum, auto


class OrderSide(Enum):
    BUY = auto()
    SELL = auto()


class OrderStatus(Enum):
    PENDING = auto()
    FILLED = auto()
    REJECTED = auto()


class SignalAction(Enum):
    BUY = auto()
    SELL = auto()
    HOLD = auto()
