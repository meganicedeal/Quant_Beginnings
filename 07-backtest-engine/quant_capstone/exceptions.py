"""
exceptions.py
-------------
From QuantBeginnings_02: custom exception classes let calling code catch
precise, meaningful failures instead of a generic Exception.
"""


class InvalidTickerError(Exception):
    """Raised when a ticker symbol fails basic sanity checks."""


class RiskLimitBreachedError(Exception):
    """Raised when a proposed trade would breach a configured risk limit."""


class InsufficientFundsError(Exception):
    """Raised when an account does not have enough cash for a trade."""
