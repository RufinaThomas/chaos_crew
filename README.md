# Market Sentinel - AI M&A Due Diligence System

A production-ready Python module for evaluating market risk of companies using financial data and AI-driven analysis.

## Overview

Market Sentinel is an intelligent agent that analyzes companies' financial metrics and market positioning to identify valuation bubbles and calculate comprehensive risk scores. Perfect for M&A professionals, investment analysts, and due diligence teams.

### Key Features

✅ **Automated Market Data Fetching** - Real-time data via yfinance  
✅ **P/E Ratio Analysis** - Compare against industry benchmarks  
✅ **Intrinsic Value Estimation** - DCF model with configurable parameters  
✅ **Volatility Assessment** - Annual volatility calculation from historical data  
✅ **Bubble Detection** - Identify overvalued companies automatically  
✅ **Risk Scoring** - Comprehensive 0-100 risk metric  
✅ **Company Comparison** - Side-by-side analysis and safer investment recommendation  
✅ **Production Quality** - Type hints, error handling, logging, modular code  

---

## Installation

### Prerequisites
- Python 3.8+
- pip

### Setup

1. **Clone or navigate to the project directory:**
   ```bash
   cd market_sentinel
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## Usage

### Single Company Analysis

Analyze a single company's market risk:

```bash
python main.py --ticker TSLA
```

**With specific industry:**
```bash
python main.py --ticker AAPL --industry TECH
```

**Pretty output:**
```bash
python main.py --ticker TSLA --format pretty
```

### Compare Two Companies

Determine which company is a safer investment:

```bash
python main.py --compare TSLA GOOGL
```

**With specific industry and pretty format:**
```bash
python main.py --compare TSLA GOOGL --industry TECH --format pretty
```

### Programmatic Usage

```python
from market_agent import MarketAgent, compare_two_companies

# Single company analysis
agent = MarketAgent()
results = agent.analyze_market_risk("TSLA", industry="TECH")
print(results)

# Compare two companies
comparison = compare_two_companies("TSLA", "GOOGL", industry="TECH")
print(comparison)
```

---

## Output Format

### Single Analysis (JSON)

```json
{
  "company": "Tesla",
  "ticker": "TSLA",
  "current_price": 260.30,
  "pe_ratio": 45.20,
  "industry_pe_avg": 25.0,
  "intrinsic_value": 210.50,
  "valuation_gap_percent": 23.60,
  "volatility_annual": 0.3452,
  "bubble_risk": "HIGH",
  "risk_score": 78
}
```

### Comparison Output

```json
{
  "company_1": {
    "ticker": "TSLA",
    "name": "Tesla",
    "risk_score": 78,
    "bubble_risk": "HIGH"
  },
  "company_2": {
    "ticker": "GOOGL",
    "name": "Alphabet Inc.",
    "risk_score": 45,
    "bubble_risk": "MEDIUM"
  },
  "recommendation": {
    "safer_investment": "GOOGL",
    "safer_company_name": "Alphabet Inc.",
    "safer_risk_score": 45,
    "risk_margin": 33.0,
    "reason": "GOOGL has 33.00 points lower risk score"
  }
}
```

---

## Metrics Explained

### P/E Ratio
Price-to-Earnings ratio. Indicates how many times a company's annual earnings the stock price represents. Compared against industry average.

### Intrinsic Value
Estimated fair value using Discounted Cash Flow (DCF) model. Based on:
- Trailing EPS
- 7% assumed growth rate
- 10% discount rate
- 5-year projection

### Valuation Gap (%)
Percentage difference between market price and intrinsic value:
- Positive: Stock is overvalued
- Negative: Stock is undervalued

### Volatility (Annual)
Standard deviation of daily returns, annualized. Higher volatility = higher risk.

### Bubble Risk
**LOW**: Fairly valued, reasonable P/E, low volatility  
**MEDIUM**: Slightly elevated valuation or volatility  
**HIGH**: Overvalued, high P/E, significant valuation gap

### Risk Score (0-100)
Comprehensive risk metric weighted as:
- **40%** Valuation gap
- **30%** Volatility
- **30%** P/E deviation from industry average

Higher score = higher risk.

---

## Configuration

Edit `config.py` to customize:

```python
# DCF Parameters
DCF_GROWTH_RATE = 0.07              # 7% growth assumption
DCF_DISCOUNT_RATE = 0.10            # 10% discount rate
DCF_PROJECTION_YEARS = 5            # 5-year projection

# Bubble Detection Thresholds
PE_THRESHOLD_MULTIPLIER = 1.5       # P/E > industry_avg * 1.5 = HIGH risk
VALUATION_GAP_HIGH = 40.0           # > 40% gap = HIGH risk
VALUATION_GAP_MEDIUM = 20.0         # > 20% gap = MEDIUM risk

# Industry Benchmarks
INDUSTRY_PE_BENCHMARKS = {
    "TECH": 25.0,
    "FINANCE": 12.0,
    "HEALTHCARE": 18.0,
    "ENERGY": 10.0,
    "DEFAULT": 15.0,
}
```

---

## Project Structure

```
market_sentinel/
├── main.py                 # CLI entry point
├── config.py               # Configuration constants
├── market_agent.py         # Main analysis agent
├── valuation.py            # Valuation models & metrics
├── utils.py                # Utility functions
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

### Module Descriptions

- **main.py**: Command-line interface with argparse. Handles single analysis and comparison modes.
- **config.py**: Centralized constants for DCF parameters, thresholds, and industry benchmarks.
- **market_agent.py**: `MarketAgent` class for data fetching and risk analysis. `compare_two_companies()` helper function.
- **valuation.py**: Core financial calculations (P/E, volatility, DCF, bubble detection, risk scoring).
- **utils.py**: Logging setup, validation, and helper functions.

---

## Error Handling

The system gracefully handles:

- ❌ Invalid ticker symbols
- ❌ Missing financial data (EPS, price)
- ❌ API failures (yfinance)
- ❌ Insufficient historical data
- ❌ Division by zero in calculations

All errors are logged and returned as None/error responses without crashing.

---

## Example Outputs

### Terminal Output (Pretty Format)

```
======================================================================
MARKET SENTINEL - M&A DUE DILIGENCE ANALYSIS
======================================================================

📊 Company: Tesla (TSLA)

💰 VALUATION METRICS:
   Current Price:        $260.30
   Intrinsic Value:      $210.50
   P/E Ratio:            45.20
   Industry Avg P/E:     25.00
   Valuation Gap:        23.60%

📈 RISK METRICS:
   Annual Volatility:    0.3452
   Bubble Risk:          HIGH
   Risk Score:           78/100

======================================================================
```

---

## API Reference

### `MarketAgent`

**Methods:**

- `fetch_market_data(ticker: str) -> Dict | None`
  - Fetches real-time market data from yfinance

- `analyze_market_risk(ticker: str, industry: str = "DEFAULT") -> Dict | None`
  - Performs complete market risk analysis

- `get_analysis_json() -> str`
  - Returns latest analysis as JSON string

### `compare_two_companies(ticker1, ticker2, industry="DEFAULT") -> Dict`

Compares market risk of two companies and returns safer investment recommendation.

---

## Requirements

- Python 3.8+
- yfinance 0.2.28+
- pandas 2.0.3+
- numpy 1.24.3+
- scipy 1.11.2+
- python-dotenv 1.0.0+

---

## Logging

The system logs all operations to stdout with timestamp and level:

```
2024-04-23 14:30:15,234 - market_agent - INFO - Successfully fetched data for TSLA
2024-04-23 14:30:16,456 - valuation - INFO - Analysis complete for TSLA - Risk Score: 78
```

Adjust log level in `config.py`:

```python
LOG_LEVEL = "DEBUG"  # or "INFO", "WARNING", "ERROR"
```

---

## Limitations & Assumptions

- **Simplified DCF**: Uses constant growth rate for projections (simplified vs. multi-stage models)
- **Historical Period**: Uses 1 year of historical data for volatility (may be insufficient in extreme markets)
- **Industry Averages**: Generic industry benchmarks; specific sector analysis recommended
- **Real-time Data**: Requires internet connection for yfinance API
- **Financial Data**: Relies on trailing EPS; may be stale during rapid business changes

---

## Future Enhancements

- Multi-stage DCF models
- Sector-specific risk factors
- ML-based bubble detection
- Historical scenario analysis
- Integration with earnings forecast APIs
- Custom P/E benchmarks by market cap

---

## License

This module is provided as-is for educational and professional use.

---

## Support & Issues

For data quality issues or unexpected results:

1. Verify ticker symbol is correct
2. Check if company is publicly traded
3. Ensure internet connection for yfinance
4. Review log output for specific errors
5. Manually verify data on financial websites

---

**Built for M&A professionals and due diligence teams.**
