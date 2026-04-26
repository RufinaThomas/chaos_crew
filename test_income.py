import yfinance as yf

stock = yf.Ticker('AAPL')

# Try income statement
try:
    income_stmt = stock.income_stmt
    if income_stmt is not None and not income_stmt.empty:
        most_recent = income_stmt.columns[0]
        print(f"Income Statement available (period: {most_recent})")
        if 'Net Income' in income_stmt.index:
            print(f"  Net Income: {income_stmt.loc['Net Income', most_recent]}")
        if 'Net Income Common Stockholders' in income_stmt.index:
            print(f"  Net Income Common: {income_stmt.loc['Net Income Common Stockholders', most_recent]}")
    else:
        print("Income statement not available")
except Exception as e:
    print(f"Error accessing income statement: {e}")

# Try quarterly
try:
    q_income_stmt = stock.quarterly_income_stmt
    if q_income_stmt is not None and not q_income_stmt.empty:
        print(f"\nQuarterly income statement available")
except Exception as e:
    print(f"Error accessing quarterly income: {e}")
