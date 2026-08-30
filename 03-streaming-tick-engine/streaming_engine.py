"""
QUANT BEGINNINGS 03 - STREAMING & ADVANCED FUNCTIONS ENGINE
=============================================================
Builds on QuantBeginnings_01 (functions, lambdas) and _02 (exceptions,
file I/O) by moving into the next block of "advanced function" concepts:
*args / **kwargs, CLOSURES, DECORATORS, GENERATORS, custom ITERATORS and
RECURSION -- all wired into a tiny simulated tick-data streaming engine,
because that's exactly the kind of code a quant writes to consume live
market data.
"""

import time
import random


# ---------------------------------------------------------------------------
# 1. *args AND **kwargs
# ---------------------------------------------------------------------------
def log_event(event_name, *args, **kwargs):
    """
    *args   -> collects any extra POSITIONAL arguments into a tuple.
    **kwargs -> collects any extra KEYWORD arguments into a dict.
    This lets one logging function accept wildly different event shapes,
    e.g. a trade fill vs. a risk-limit breach, without overloading it.
    """
    extra_positional = ", ".join(str(a) for a in args)
    extra_named = ", ".join(f"{k}={v}" for k, v in kwargs.items())
    print(f"[EVENT] {event_name} | args=({extra_positional}) | kwargs=({extra_named})")


# ---------------------------------------------------------------------------
# 2. CLOSURES
# ---------------------------------------------------------------------------
def make_moving_average_tracker(window: int):
    """
    A CLOSURE: the inner function 'update' remembers the 'prices' list and
    'window' from the enclosing scope even after make_moving_average_tracker
    has returned. This is how you build a stateful indicator (like an EMA
    or SMA tracker) without writing a full class for it.
    """
    prices = []

    def update(new_price):
        prices.append(new_price)
        if len(prices) > window:
            prices.pop(0)  # keep only the last `window` prices
        return sum(prices) / len(prices)

    return update


# ---------------------------------------------------------------------------
# 3. DECORATORS
# ---------------------------------------------------------------------------
def timed(func):
    """
    A DECORATOR wraps a function to add behavior (timing, logging,
    retries...) WITHOUT touching the original function's code. Quants use
    this constantly to time pricing/backtest functions.
    """
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"  ({func.__name__} took {elapsed_ms:.3f} ms)")
        return result
    return wrapper


def retry(times: int):
    """
    A DECORATOR FACTORY: a decorator that itself takes arguments.
    Retries a flaky operation (like a market-data connection) up to
    `times` before giving up -- common defensive pattern for live feeds.
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except ConnectionError as e:
                    last_error = e
                    print(f"  attempt {attempt}/{times} failed: {e}")
            raise last_error
        return wrapper
    return decorator


@retry(times=3)
def flaky_price_fetch(ticker: str):
    """Simulates an unreliable market-data call that sometimes drops."""
    if random.random() < 0.6:
        raise ConnectionError(f"feed dropped while fetching {ticker}")
    return round(random.uniform(50, 500), 2)


@timed
def binomial_option_price(spot, strike, up_factor, down_factor, steps, is_call=True):
    """
    RECURSION: a classic binomial-tree option pricer. Each call branches
    into an "up" move and a "down" move until `steps` reaches 0 -- the
    textbook example of recursion applied to real quant finance.
    """
    if steps == 0:
        payoff = max(spot - strike, 0) if is_call else max(strike - spot, 0)
        return payoff

    # The decorated function itself just kicks off the plain recursive
    # helper below -- keeping @timed on the OUTER call only, so we don't
    # print a timing line for every single recursive branch.
    return _binomial_recursive(spot, strike, up_factor, down_factor, steps, is_call)


def _binomial_recursive(spot, strike, up_factor, down_factor, steps, is_call):
    """Plain (undecorated) recursive helper used internally by the tree."""
    if steps == 0:
        return max(spot - strike, 0) if is_call else max(strike - spot, 0)
    up_value = _binomial_recursive(spot * up_factor, strike, up_factor, down_factor, steps - 1, is_call)
    down_value = _binomial_recursive(spot * down_factor, strike, up_factor, down_factor, steps - 1, is_call)
    return 0.5 * (up_value + down_value)


# ---------------------------------------------------------------------------
# 4. GENERATORS (yield)
# ---------------------------------------------------------------------------
def tick_stream(ticker: str, num_ticks: int):
    """
    A GENERATOR function: instead of building a full list of ticks in
    memory (bad for a live, potentially infinite feed), it YIELDS one
    tick at a time and pauses in between -- exactly how a real market
    data socket callback behaves.
    """
    price = 100.0
    for i in range(num_ticks):
        price += random.uniform(-1, 1)
        yield {"ticker": ticker, "tick": i, "price": round(price, 2)}


# ---------------------------------------------------------------------------
# 5. CUSTOM ITERATOR (class-based, __iter__ / __next__)
# ---------------------------------------------------------------------------
class OrderBookIterator:
    """
    A hand-built ITERATOR: implements __iter__ (returns self) and
    __next__ (returns the next item, or raises StopIteration when done).
    This is what for-loops rely on under the hood, and it's the same
    machinery generators use automatically.
    """
    def __init__(self, levels):
        self._levels = levels
        self._index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._index >= len(self._levels):
            raise StopIteration
        level = self._levels[self._index]
        self._index += 1
        return level


# ---------------------------------------------------------------------------
# PUTTING IT ALL TOGETHER
# ---------------------------------------------------------------------------
def run_demo():
    print("=== QuantBeginnings_03: Streaming & Advanced Functions Engine ===\n")

    # *args / **kwargs
    log_event("TRADE_FILL", "JSQ", 100, price=182.35, side="BUY")
    log_event("RISK_BREACH", limit="VaR", value=15000)

    # closures: a live-updating moving average
    print("\n--- Closure-based moving average (window=3) ---")
    sma3 = make_moving_average_tracker(window=3)
    for p in [100, 102, 101, 105, 99]:
        print(f"  new price {p} -> SMA(3) = {sma3(p):.2f}")

    # decorators
    print("\n--- Retry decorator on a flaky feed ---")
    random.seed(7)
    price = flaky_price_fetch("JSQ")
    print(f"  Got price: {price}")

    print("\n--- Timed recursive binomial option pricer ---")
    price = binomial_option_price(spot=100, strike=95, up_factor=1.05, down_factor=0.95, steps=8, is_call=True)
    print(f"  Approx call price: {price:.4f}")

    # generators
    print("\n--- Generator-based tick stream ---")
    for tick in tick_stream("HRT", num_ticks=5):
        print(f"  {tick}")

    # custom iterator
    print("\n--- Custom OrderBookIterator ---")
    book = OrderBookIterator([("BID", 99.5, 200), ("BID", 99.4, 500), ("ASK", 99.6, 300)])
    for level in book:
        print(f"  level: {level}")


if __name__ == "__main__":
    run_demo()
