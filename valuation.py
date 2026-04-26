"""Improved valuation models and metrics calculation."""

import math
from typing import Optional
import numpy as np
import pandas as pd

from utils import safe_divide, setup_logger

logger = setup_logger(__name__)


# ----------------------------
# Tuned assumptions
# ----------------------------

DCF_GROWTH_RATE = 0.12
DCF_DISCOUNT_RATE = 0.10
TERMINAL_GROWTH = 0.03
DCF_PROJECTION_YEARS = 10

INDUSTRY_PE_BENCHMARKS = {
    "TECH": 30,
    "AUTO": 35,
    "DEFAULT": 25
}

PE_THRESHOLD_MULTIPLIER = 2.0

VOLATILITY_HIGH_THRESHOLD = 0.60
VOLATILITY_MEDIUM_THRESHOLD = 0.35

VAL_GAP_HIGH = 100
VAL_GAP_MEDIUM = 40


# ----------------------------
# P/E
# ----------------------------

def calculate_pe_ratio(
    price: float,
    eps: float
) -> Optional[float]:

    if eps is None or eps <= 0:
        return None

    pe = safe_divide(price, eps, default=None)

    if pe is not None and pe < 0:
        return None

    return pe


# ----------------------------
# Volatility
# ----------------------------

def calculate_volatility(
    historical_prices: pd.Series
) -> Optional[float]:

    if historical_prices is None or len(historical_prices) < 2:
        return None

    try:
        returns = historical_prices.pct_change().dropna()

        if len(returns) < 2:
            return None

        vol = returns.std() * np.sqrt(252)

        return float(vol)

    except Exception as e:
        logger.error(f"Volatility error: {e}")
        return None


# ----------------------------
# Two-stage DCF
# ----------------------------

def calculate_intrinsic_value_dcf(
    current_eps: float,
    growth_rate: float = DCF_GROWTH_RATE,
    discount_rate: float = DCF_DISCOUNT_RATE,
    projection_years: int = DCF_PROJECTION_YEARS,
    terminal_growth: float = TERMINAL_GROWTH
) -> Optional[float]:

    if current_eps is None or current_eps <= 0:
        return None

    if discount_rate <= terminal_growth:
        return None

    try:
        pv = 0

        for year in range(1, projection_years + 1):
            cf = current_eps * ((1 + growth_rate) ** year)

            pv += cf / ((1 + discount_rate) ** year) 

        final_cf = current_eps * (
            (1 + growth_rate) ** projection_years
        )

        terminal_value = (
            final_cf *
            (1 + terminal_growth)
        ) / (
            discount_rate - terminal_growth
        )

        terminal_pv = terminal_value / (
            (1 + discount_rate) ** projection_years
        )

        innovation_premium = 1.20

        intrinsic = (
            pv + terminal_pv
        ) * innovation_premium

        return round(intrinsic, 2)

    except Exception as e:
        logger.error(f"DCF error: {e}")
        return None


# ----------------------------
# Hybrid valuation
# ----------------------------

def calculate_hybrid_intrinsic_value(
    current_eps,
    industry="AUTO"
):
    try:

        industry_pe = INDUSTRY_PE_BENCHMARKS.get(
            industry.upper(),
            35
        )

        # Growth multiple valuation
        growth_multiple = industry_pe * 3.0

        multiple_value = (
            current_eps *
            growth_multiple
        )

        # Existing DCF
        dcf = calculate_intrinsic_value_dcf(
            current_eps
        )

        # Stronger blend toward growth valuation
        intrinsic = (
            0.35 * dcf +
            0.65 * multiple_value
        )

        return round(
            intrinsic,
            2
        )

    except Exception as e:
        logger.error(e)
        return None


# ----------------------------
# Bubble detection
# ----------------------------

def detect_bubble_risk(
    pe_ratio: Optional[float],
    valuation_gap: float,
    volatility: Optional[float],
    industry: str = "DEFAULT"
) -> str:

    score = 0

    # P/E risk
    if pe_ratio:
        industry_pe = INDUSTRY_PE_BENCHMARKS.get(
            industry.upper(),
            25
        )

        if pe_ratio > industry_pe * PE_THRESHOLD_MULTIPLIER:
            score += 2


    # Valuation gap risk
    if valuation_gap > VAL_GAP_HIGH:
        score += 2

    elif valuation_gap > VAL_GAP_MEDIUM:
        score += 1


    # Volatility risk
    if volatility:

        if volatility > VOLATILITY_HIGH_THRESHOLD:
            score += 2

        elif volatility > VOLATILITY_MEDIUM_THRESHOLD:
            score += 1


    # Risk classification
    if score >= 5:
        return "HIGH"

    elif score >= 3:
        return "MEDIUM-HIGH"

    elif score >= 2:
        return "MEDIUM"

    else:
        return "LOW"
# ----------------------------
# Improved risk score
# ----------------------------

def calculate_market_risk_score(
    valuation_gap_percent,
    volatility,
    pe_ratio,
    industry_pe=35
):

    score=0


    # ------------------
    # softer log penalty
    # ------------------

    gap_score=min(
        np.log1p(
            abs(valuation_gap_percent)
        )*10,
        55
    )

    score += gap_score*0.30



    # ------------------
    # volatility
    # ------------------

    if volatility:

        vol_score=min(
            (volatility/0.60)*100,
            100
        )

        score += vol_score*0.25



    # ------------------
    # growth-adjusted P/E
    # soften extreme growth stocks
    # ------------------

    if pe_ratio and industry_pe:

        pe_dev=(
            pe_ratio/industry_pe
        )

        # cap overreaction
        pe_score=min(
            np.log1p(pe_dev)*20,
            45
        )

        score += pe_score*0.35



    # ------------------
    # growth stock adjustment
    # ------------------

    if pe_ratio and pe_ratio>150:
        score -=4


    return max(
        0,
        min(
            int(round(score)),
            100
        )
    )