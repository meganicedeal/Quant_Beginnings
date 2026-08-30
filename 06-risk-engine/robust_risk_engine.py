"""
QUANT BEGINNINGS 06 - ROBUST RISK ENGINE
===========================================
The final "new concepts" file before the capstone. It covers the tools
that turn a quant script into production-grade, testable code: NUMPY
vectorized math, basic STATISTICS (mean/std/correlation/Sharpe ratio),
REGULAR EXPRESSIONS for parsing messy trade confirmations, DATETIME
handling for market sessions, the LOGGING module (instead of print),
TYPE HINTS everywhere, and a small UNIT TEST suite to prove the math
is correct.
"""

from __future__ import annotations

import re
import logging
from datetime import datetime, time as dtime
import unittest

import numpy as np

# ---------------------------------------------------------------------------
# 1. LOGGING (instead of scattering print() everywhere)
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("risk_engine")


# ---------------------------------------------------------------------------
# 2. TYPE HINTS
# ---------------------------------------------------------------------------
# Annotating parameters/returns (list[float], -> float, etc.) doesn't
# change runtime behavior, but it documents intent and lets tools catch
# mistakes before the code ever runs -- valuable in any serious codebase.
def daily_returns(prices: list[float]) -> np.ndarray:
    """Converts a list of prices into an array of simple daily returns."""
    price_array = np.array(prices, dtype=float)
    return (price_array[1:] - price_array[:-1]) / price_array[:-1]


# ---------------------------------------------------------------------------
# 3. NUMPY VECTORIZED MATH + BASIC STATISTICS
# ---------------------------------------------------------------------------
def annualized_volatility(returns: np.ndarray, periods_per_year: int = 252) -> float:
    """Vectorized std-dev, scaled to an annual figure (classic quant metric)."""
    return float(np.std(returns) * np.sqrt(periods_per_year))


def sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.0,
                  periods_per_year: int = 252) -> float:
    """
    Sharpe ratio = (mean excess return / volatility), annualized.
    Entirely vectorized -- no manual loops needed thanks to NumPy.
    """
    excess = returns - (risk_free_rate / periods_per_year)
    if np.std(excess) == 0:
        return 0.0
    return float(np.mean(excess) / np.std(excess) * np.sqrt(periods_per_year))


def correlation_matrix(returns_by_ticker: dict[str, np.ndarray]) -> np.ndarray:
    """Stacks multiple return series and computes a correlation matrix."""
    stacked = np.vstack(list(returns_by_ticker.values()))
    return np.corrcoef(stacked)


# ---------------------------------------------------------------------------
# 4. REGULAR EXPRESSIONS
# ---------------------------------------------------------------------------
# Trade confirmations often arrive as semi-structured text (from a broker
# email, an OMS log line, etc.) -- regex is how you reliably pull the
# structured fields back out.
TRADE_CONFIRM_PATTERN = re.compile(
    r"(?P<side>BUY|SELL)\s+(?P<qty>\d+)\s+(?P<ticker>[A-Z]{2,6})\s*@\s*(?P<price>\d+\.\d+)"
)


def parse_trade_confirmation(line: str) -> dict | None:
    """Extracts side/qty/ticker/price from a raw confirmation string."""
    match = TRADE_CONFIRM_PATTERN.search(line)
    if not match:
        logger.warning("Could not parse confirmation line: %r", line)
        return None
    data = match.groupdict()
    return {
        "side": data["side"],
        "quantity": int(data["qty"]),
        "ticker": data["ticker"],
        "price": float(data["price"]),
    }


# ---------------------------------------------------------------------------
# 5. DATETIME HANDLING
# ---------------------------------------------------------------------------
MARKET_OPEN = dtime(9, 30)
MARKET_CLOSE = dtime(16, 0)


def is_market_open(now: datetime) -> bool:
    """Simple session check: is `now`'s wall-clock time within market hours?"""
    return MARKET_OPEN <= now.time() <= MARKET_CLOSE


def seconds_to_close(now: datetime) -> float:
    """How many seconds remain until the close, given a timestamp today."""
    close_today = now.replace(
        hour=MARKET_CLOSE.hour, minute=MARKET_CLOSE.minute, second=0, microsecond=0
    )
    return max((close_today - now).total_seconds(), 0.0)


# ---------------------------------------------------------------------------
# 6. UNIT TESTING
# ---------------------------------------------------------------------------
# Quant code that touches money needs to be provably correct. unittest
# lets us assert expected outputs for known inputs, and catches
# regressions automatically the next time this file changes.
class TestRiskEngine(unittest.TestCase):
    def test_daily_returns(self):
        returns = daily_returns([100, 110, 99])
        np.testing.assert_almost_equal(returns, [0.10, -0.10])

    def test_annualized_volatility_of_zero_series_is_zero(self):
        flat_returns = np.array([0.0, 0.0, 0.0])
        self.assertEqual(annualized_volatility(flat_returns), 0.0)

    def test_sharpe_ratio_positive_for_uptrend(self):
        returns = np.array([0.01, 0.02, 0.015, 0.018])
        self.assertGreater(sharpe_ratio(returns), 0)

    def test_parse_trade_confirmation_valid_line(self):
        parsed = parse_trade_confirmation("Client confirms: BUY 100 JSQ @ 182.35 settled T+2")
        self.assertEqual(parsed, {"side": "BUY", "quantity": 100, "ticker": "JSQ", "price": 182.35})

    def test_parse_trade_confirmation_invalid_line(self):
        self.assertIsNone(parse_trade_confirmation("no trade info here"))

    def test_market_hours(self):
        during = datetime(2026, 8, 28, 12, 0)
        after = datetime(2026, 8, 28, 20, 0)
        self.assertTrue(is_market_open(during))
        self.assertFalse(is_market_open(after))


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    logger.info("=== QuantBeginnings_06: Robust Risk Engine ===")

    prices = [100, 102, 101, 105, 99, 97, 103]
    returns = daily_returns(prices)
    logger.info("Daily returns: %s", np.round(returns, 4))
    logger.info("Annualized volatility: %.4f", annualized_volatility(returns))
    logger.info("Sharpe ratio: %.4f", sharpe_ratio(returns, risk_free_rate=0.02))

    returns_by_ticker = {
        "JSQ": daily_returns([180, 182, 179, 185]),
        "DRW": daily_returns([95, 96, 94, 97]),
    }
    corr = correlation_matrix(returns_by_ticker)
    logger.info("Correlation matrix:\n%s", corr)

    confirmations = [
        "Client confirms: BUY 100 JSQ @ 182.35 settled T+2",
        "SELL 250 HRT @ 44.10",
        "garbage line, ignore me",
    ]
    for line in confirmations:
        parsed = parse_trade_confirmation(line)
        if parsed:
            logger.info("Parsed confirmation: %s", parsed)

    now = datetime(2026, 8, 30, 14, 45)
    logger.info("Is market open at %s? %s", now.time(), is_market_open(now))
    logger.info("Seconds to close: %.0f", seconds_to_close(now))


if __name__ == "__main__":
    run_demo()
    print("\n=== Running unit test suite ===")
    unittest.main(argv=["ignored"], exit=False, verbosity=2)
