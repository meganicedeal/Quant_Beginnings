"""
QUANT BEGINNINGS 02 - MARKET DATA TOOLKIT
==========================================
Picks up right where QuantBeginnings_01 left off (variables, operators,
control flow, functions, basic OOP) and moves into the next natural block
of Python concepts: STRING HANDLING, COMPREHENSIONS, EXCEPTION HANDLING
and FILE I/O -- all applied to something a quant deals with every day:
loading, cleaning and validating raw market data.
"""

import csv
import os
from datetime import datetime

DATA_FILE = "prices.csv"


# ---------------------------------------------------------------------------
# 1. STRING METHODS & F-STRINGS
# ---------------------------------------------------------------------------
# Quant reports are full of formatted numbers -> f-strings are the modern,
# readable way to build them (replacing old % formatting or .format()).
def format_report_line(ticker: str, price: float, pnl_pct: float) -> str:
    # .upper() / .ljust() are string METHODS -> strings are objects with
    # built-in behavior, same idea as the "methods operate on data" concept
    # from the OOP notes, just applied to Python's built-in str type.
    ticker_clean = ticker.strip().upper()
    arrow = "UP" if pnl_pct >= 0 else "DOWN"
    return f"{ticker_clean.ljust(6)} | price={price:>8.2f} | {pnl_pct:+.2f}% {arrow}"


# ---------------------------------------------------------------------------
# 2. CUSTOM EXCEPTIONS
# ---------------------------------------------------------------------------
# Just like a class models a real-world "thing" (a Stock, a Car), a custom
# exception class models a real-world PROBLEM so we can catch it precisely
# instead of catching a generic Exception and guessing what went wrong.
class InvalidTickerError(Exception):
    """Raised when a ticker symbol fails basic sanity checks."""
    pass


class StalePriceError(Exception):
    """Raised when a price row is older than the freshness threshold."""
    pass


# ---------------------------------------------------------------------------
# 3. EXCEPTION HANDLING: try / except / else / finally / raise
# ---------------------------------------------------------------------------
def validate_row(ticker: str, price_str: str) -> tuple:
    """
    Validates one raw CSV row of market data.
    Demonstrates the full try/except/else/finally flow.
    """
    try:
        # Deliberately risky operations that might throw:
        if not ticker.isalnum():
            raise InvalidTickerError(f"'{ticker}' is not a valid ticker")
        price = float(price_str)          # ValueError if price_str is garbage
        if price <= 0:
            raise ValueError(f"Price must be positive, got {price}")

    except InvalidTickerError as e:
        print(f"  [SKIP] Ticker problem: {e}")
        return None

    except ValueError as e:
        print(f"  [SKIP] Price problem: {e}")
        return None

    else:
        # 'else' runs ONLY if no exception was raised -> the "happy path".
        print(f"  [OK]   {ticker} -> {price}")
        return (ticker, price)

    finally:
        # 'finally' ALWAYS runs, exception or not -> good place for cleanup
        # or logging that a row was processed, no matter the outcome.
        pass  # (kept explicit here just to show where cleanup would go)


# ---------------------------------------------------------------------------
# 4. FILE I/O + CONTEXT MANAGERS (the 'with' statement)
# ---------------------------------------------------------------------------
def create_sample_price_file(path: str) -> None:
    """
    Writes a small CSV of raw (and slightly dirty) market data, so the
    rest of the script has something realistic to clean and read back.
    'with' automatically closes the file even if an error happens inside
    the block -- this is Python's version of "no need to call close()
    manually", similar in spirit to how destructors clean up resources.
    """
    rows = [
        ("JSQ", "182.35"),
        ("drw", "97.10"),
        ("H!RT", "44.00"),      # bad ticker -> will be rejected
        ("TWOSIGMA", "-12.50"),  # bad price -> will be rejected
        ("HRT", "not_a_number"),  # bad price -> will be rejected
        ("XTX", "301.75"),
    ]
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ticker", "price"])
        writer.writerows(rows)


def load_clean_prices(path: str) -> list:
    """Reads the CSV back and validates every row using validate_row()."""
    clean_prices = []
    with open(path, "r", newline="") as f:
        reader = csv.reader(f)
        next(reader)  # skip header row
        for ticker, price_str in reader:
            result = validate_row(ticker, price_str)
            if result is not None:
                clean_prices.append(result)
    return clean_prices


# ---------------------------------------------------------------------------
# 5. COMPREHENSIONS (list / dict / set) + enumerate() / zip()
# ---------------------------------------------------------------------------
def analyze_book(clean_prices: list) -> None:
    prev_prices = {"JSQ": 178.10, "DRW": 99.00, "XTX": 295.00}

    # LIST comprehension: build formatted report lines in one line.
    report_lines = [
        format_report_line(
            ticker, price,
            ((price - prev_prices.get(ticker, price)) / prev_prices.get(ticker, price)) * 100,
        )
        for ticker, price in clean_prices
    ]

    # DICT comprehension: ticker -> price lookup table.
    price_lookup = {ticker: price for ticker, price in clean_prices}

    # SET comprehension: unique first letters of every surviving ticker
    # (a silly but clear example of set comprehension syntax).
    first_letters = {ticker[0] for ticker, _ in clean_prices}

    print("\n--- Clean book report (list comprehension) ---")
    for line in report_lines:
        print(line)

    print("\nPrice lookup dict (dict comprehension):", price_lookup)
    print("Unique starting letters (set comprehension):", first_letters)

    # enumerate(): get index + value together, useful for numbering trades.
    print("\n--- Numbered trade blotter (enumerate) ---")
    for i, (ticker, price) in enumerate(clean_prices, start=1):
        print(f"  Trade #{i}: {ticker} @ {price}")

    # zip(): pair up two related sequences element by element.
    tickers = [t for t, _ in clean_prices]
    prices = [p for _, p in clean_prices]
    print("\n--- Zipped ticker/price pairs ---")
    for ticker, price in zip(tickers, prices):
        print(f"  {ticker}: {price}")


# ---------------------------------------------------------------------------
# 6. MODULES: os and datetime, used together for a simple "freshness" check
# ---------------------------------------------------------------------------
def check_file_freshness(path: str, max_age_seconds: int = 60) -> None:
    try:
        modified_ts = os.path.getmtime(path)
        age = datetime.now().timestamp() - modified_ts
        if age > max_age_seconds:
            raise StalePriceError(f"{path} is {age:.0f}s old (limit {max_age_seconds}s)")
        print(f"\nData file freshness OK ({age:.2f}s old).")
    except StalePriceError as e:
        print(f"\n[WARNING] {e}")


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_02: Market Data Toolkit ===\n")
    create_sample_price_file(DATA_FILE)

    print("Validating raw rows:")
    clean_prices = load_clean_prices(DATA_FILE)

    analyze_book(clean_prices)
    check_file_freshness(DATA_FILE)

    os.remove(DATA_FILE)  # tidy up the sample file


if __name__ == "__main__":
    run_demo()
