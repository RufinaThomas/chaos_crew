"""Configuration constants for market_sentinel."""

# DCF Model Parameters
DCF_GROWTH_RATE = 0.07  # 7% default growth rate
DCF_DISCOUNT_RATE = 0.10  # 10% discount rate
DCF_PROJECTION_YEARS = 5  # 5-year projection period

# Industry Benchmarks (P/E Ratios)
INDUSTRY_PE_BENCHMARKS = {
    "TECH": 30.0,
    "AUTO": 35.0,
    "FINANCE": 12.0,
    "HEALTHCARE": 18.0,
    "ENERGY": 10.0,
    "DEFAULT": 25.0
}

# Bubble Detection Thresholds
PE_THRESHOLD_MULTIPLIER = 1.5  # P/E > industry_avg * 1.5 → HIGH risk
VALUATION_GAP_HIGH = 40.0  # > 40% gap → HIGH risk
VALUATION_GAP_MEDIUM = 20.0  # > 20% gap → MEDIUM risk

# Risk Score Weights
WEIGHT_VALUATION_GAP = 0.40
WEIGHT_VOLATILITY = 0.30
WEIGHT_PE_DEVIATION = 0.30

# Volatility Normalization (annual)
VOLATILITY_HIGH_THRESHOLD = 0.35  # > 35% volatility → HIGH
VOLATILITY_MEDIUM_THRESHOLD = 0.20  # > 20% volatility → MEDIUM

# API & Retry Settings
MAX_RETRIES = 3
RETRY_DELAY = 1  # seconds
HISTORICAL_PERIOD = "1y"  # 1 year of historical data

# Logging
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"
