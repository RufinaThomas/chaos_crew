import yfinance as yf
import pandas as pd

# Test with AAPL to see cashflow structure
stock = yf.Ticker('AAPL')
cf = stock.cashflow

if cf is not None and not cf.empty:
    print("Cashflow Index (all rows):")
    for idx in cf.index:
        print(f"  {idx}")
    print()
    print(f"Most recent period: {cf.columns[0]}")
else:
    print("Cashflow not available")
