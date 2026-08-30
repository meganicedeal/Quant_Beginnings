# QuantBeginnings Capstone

A small backtesting engine that summarizes the whole `QuantBeginnings_01`
through `_06` series in one runnable project.

## Structure

```
quant_capstone/
    enums.py        # OrderSide, OrderStatus, SignalAction (QB_04)
    exceptions.py   # custom exceptions (QB_02)
    instruments.py  # abstraction, inheritance, polymorphism, encapsulation,
                     # operator overloading, dataclasses (QB_01 / QB_04)
    risk.py         # numpy, statistics, decorators, type hints, logging (QB_03 / QB_06)
    patterns.py     # Singleton, Factory, Observer, Strategy (QB_05)
    engine.py        # generators, context managers, exception handling,
                     # comprehensions, lambda -- ties everything together
main.py             # entry point: runs two mini backtests
requirements.txt
```

## Run it

```bash
pip install -r requirements.txt
python main.py
```

## What it does

Streams simulated ticks for a ticker, feeds them through an Observer-based
price feed, lets a pluggable Strategy (momentum or mean-reversion) decide
BUY/SELL/HOLD on every tick, executes trades against an `Account` while
enforcing a risk limit, and finally prints annualized volatility, Sharpe
ratio and historical VaR for the realized price path.
