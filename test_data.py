import yfinance as yf

stock = yf.Ticker('AAPL')
info = stock.info
cf = stock.cashflow

print("From info dict:")
print(f"  net_income: {info.get('netIncome')}")
print(f"  total_revenue: {info.get('totalRevenue')}")
print(f"  ebitda: {info.get('ebitda')}")

if cf is not None and not cf.empty:
    most_recent = cf.columns[0]
    print(f"\nFrom cashflow statement (period: {most_recent}):")
    print(f"  Operating Cash Flow: {cf.loc['Operating Cash Flow', most_recent] if 'Operating Cash Flow' in cf.index else 'NOT FOUND'}")
    print(f"  Capital Expenditure: {cf.loc['Capital Expenditure', most_recent] if 'Capital Expenditure' in cf.index else 'NOT FOUND'}")
    print(f"  Free Cash Flow: {cf.loc['Free Cash Flow', most_recent] if 'Free Cash Flow' in cf.index else 'NOT FOUND'}")
