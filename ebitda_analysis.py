"""EBITDA analysis module for financial risk assessment."""

import logging
from typing import Dict, Optional, Any
import numpy as np

from utils import setup_logger, safe_divide

logger = setup_logger(__name__)


# ----------------------------
# EBITDA Analysis Constants
# ----------------------------

EBITDA_MARGIN_HIGH = 0.30  # > 30% → HIGH quality
EBITDA_MARGIN_MEDIUM = 0.15  # > 15% → MEDIUM quality
EBITDA_MARGIN_LOW = 0.05  # < 5% → LOW quality

INDUSTRY_EBITDA_BENCHMARKS = {
    "TECH": 0.35,
    "AUTO": 0.12,
    "FINANCE": 0.40,
    "HEALTHCARE": 0.25,
    "ENERGY": 0.20,
    "DEFAULT": 0.18
}


# ----------------------------
# EBITDA Margin Calculation
# ----------------------------

def calculate_ebitda_margin(
    ebitda: Optional[float],
    revenue: Optional[float]
) -> Optional[float]:
    """
    Calculate EBITDA margin as percentage of revenue.
    
    EBITDA Margin = EBITDA / Revenue
    
    Args:
        ebitda: Earnings Before Interest, Taxes, Depreciation, Amortization
        revenue: Total company revenue
    
    Returns:
        EBITDA margin as decimal (e.g., 0.25 = 25%), or None if invalid
    
    Raises:
        None - Returns None on invalid inputs instead
    
    Example:
        >>> calculate_ebitda_margin(100, 400)
        0.25
    """
    if ebitda is None or revenue is None:
        logger.warning("EBITDA or revenue is None")
        return None
    
    if revenue <= 0:
        logger.warning(f"Invalid revenue: {revenue}")
        return None
    
    try:
        margin = safe_divide(ebitda, revenue, default=None)
        
        # EBITDA margin should be between -1 and 1 for sanity check
        if margin is not None and (-1 <= margin <= 1):
            return margin
        
        logger.warning(f"EBITDA margin out of reasonable range: {margin}")
        return None
    
    except Exception as e:
        logger.error(f"Error calculating EBITDA margin: {e}")
        return None


# ----------------------------
# EBITDA Analysis
# ----------------------------

def analyze_ebitda(
    ebitda: Optional[float],
    revenue: Optional[float],
    industry: str = "DEFAULT",
    historical_ebitda: Optional[list] = None
) -> Optional[Dict[str, Any]]:
    """
    Comprehensive EBITDA analysis including margin, trend, and risk scoring.
    
    Args:
        ebitda: Current EBITDA value
        revenue: Current revenue
        industry: Industry sector for benchmark comparison
        historical_ebitda: List of historical EBITDA values for trend analysis
    
    Returns:
        Dictionary with analysis results:
        {
            "ebitda_margin": float,
            "margin_quality": str,  # "HIGH", "MEDIUM", "LOW"
            "vs_industry_benchmark": float,
            "trend": str,  # "IMPROVING", "STABLE", "DECLINING"
            "risk_score": float,  # 0-100
            "insights": [str]
        }
        Returns None on critical errors
    
    Example:
        >>> result = analyze_ebitda(100, 400, "TECH")
        >>> result["margin_quality"]
        "MEDIUM"
    """
    if ebitda is None or revenue is None:
        logger.error("Missing EBITDA or revenue for analysis")
        return None
    
    try:
        # Calculate current margin
        margin = calculate_ebitda_margin(ebitda, revenue)
        if margin is None:
            return None
        
        # Determine margin quality
        if margin >= EBITDA_MARGIN_HIGH:
            margin_quality = "HIGH"
        elif margin >= EBITDA_MARGIN_MEDIUM:
            margin_quality = "MEDIUM"
        else:
            margin_quality = "LOW"
        
        # Get industry benchmark
        industry_upper = industry.upper()
        benchmark = INDUSTRY_EBITDA_BENCHMARKS.get(
            industry_upper,
            INDUSTRY_EBITDA_BENCHMARKS["DEFAULT"]
        )
        
        # Calculate variance vs benchmark
        vs_benchmark = safe_divide(
            (margin - benchmark),
            benchmark,
            default=0
        ) * 100
        
        # Analyze trend (if historical data provided)
        trend = "STABLE"
        if historical_ebitda and len(historical_ebitda) > 1:
            # TODO: Implement trend analysis
            # Use linear regression or simple comparison
            trend = _analyze_ebitda_trend(historical_ebitda)
        
        # Calculate risk score (0-100, higher = more risk)
        risk_score = _calculate_ebitda_risk_score(
            margin,
            vs_benchmark,
            trend
        )
        
        insights = _generate_ebitda_insights(
            margin,
            margin_quality,
            vs_benchmark,
            trend
        )
        
        analysis = {
            "ebitda_margin": round(margin * 100, 2),
            "margin_quality": margin_quality,
            "vs_industry_benchmark": round(vs_benchmark, 2),
            "trend": trend,
            "risk_score": round(risk_score, 2),
            "insights": insights
        }
        
        logger.info(f"EBITDA analysis completed: {margin_quality} quality")
        return analysis
    
    except Exception as e:
        logger.error(f"Error in EBITDA analysis: {e}")
        return None


# ----------------------------
# TODO: EV/EBITDA Multiples
# ----------------------------

def calculate_ev_ebitda_multiple(
    enterprise_value: Optional[float],
    ebitda: Optional[float]
) -> Optional[float]:
    """
    Calculate EV/EBITDA valuation multiple.
    
    EV/EBITDA = Enterprise Value / EBITDA
    
    Args:
        enterprise_value: Market cap + debt - cash
        ebitda: Earnings before interest, taxes, depreciation, amortization
    
    Returns:
        EV/EBITDA multiple or None if invalid
    
    TODO:
        - Implement comparable company analysis
        - Add peer benchmarking
        - Consider seasonal adjustments
    """
    if enterprise_value is None or ebitda is None:
        logger.warning("Missing enterprise_value or ebitda")
        return None
    
    if ebitda <= 0:
        logger.warning(f"Invalid EBITDA: {ebitda}")
        return None
    
    try:
        multiple = safe_divide(enterprise_value, ebitda, default=None)
        
        # Sanity check: EV/EBITDA typically between 5x and 20x
        if multiple is not None and (5 <= multiple <= 25):
            return multiple
        
        logger.warning(f"EV/EBITDA multiple out of typical range: {multiple}")
        return None
    
    except Exception as e:
        logger.error(f"Error calculating EV/EBITDA: {e}")
        return None


# ----------------------------
# Helper Functions
# ----------------------------

def _analyze_ebitda_trend(
    historical_ebitda: list
) -> str:
    """
    Analyze EBITDA trend from historical data.
    
    Args:
        historical_ebitda: List of historical EBITDA values
    
    Returns:
        "IMPROVING", "STABLE", or "DECLINING"
    
    TODO:
        - Use linear regression for better trend detection
        - Handle seasonal variations
        - Consider volatility
    """
    if not historical_ebitda or len(historical_ebitda) < 2:
        return "STABLE"
    
    try:
        # Simple comparison: recent vs older
        recent = np.mean(historical_ebitda[-3:]) if len(historical_ebitda) >= 3 else historical_ebitda[-1]
        older = np.mean(historical_ebitda[0:3]) if len(historical_ebitda) >= 3 else historical_ebitda[0]
        
        if recent > older * 1.1:
            return "IMPROVING"
        elif recent < older * 0.9:
            return "DECLINING"
        else:
            return "STABLE"
    
    except Exception as e:
        logger.error(f"Error analyzing EBITDA trend: {e}")
        return "STABLE"


def _calculate_ebitda_risk_score(
    margin: float,
    vs_benchmark: float,
    trend: str
) -> float:
    """
    Calculate composite EBITDA risk score (0-100, higher = more risk).
    
    Args:
        margin: EBITDA margin as decimal
        vs_benchmark: Percentage variance vs industry benchmark
        trend: Trend direction ("IMPROVING", "STABLE", "DECLINING")
    
    Returns:
        Risk score (0-100)
    """
    risk = 50  # Base risk
    
    # Margin component (lower margin = higher risk)
    if margin < 0:
        risk += 30
    elif margin < EBITDA_MARGIN_LOW:
        risk += 25
    elif margin < EBITDA_MARGIN_MEDIUM:
        risk += 10
    elif margin >= EBITDA_MARGIN_HIGH:
        risk -= 15
    
    # Benchmark comparison component
    if vs_benchmark < -30:
        risk += 20
    elif vs_benchmark < -10:
        risk += 10
    elif vs_benchmark > 30:
        risk -= 10
    
    # Trend component
    if trend == "DECLINING":
        risk += 15
    elif trend == "IMPROVING":
        risk -= 10
    
    return max(0, min(100, risk))


def _generate_ebitda_insights(
    margin: float,
    margin_quality: str,
    vs_benchmark: float,
    trend: str
) -> list:
    """
    Generate human-readable insights from EBITDA analysis.
    
    Args:
        margin: EBITDA margin as percentage (0-100)
        margin_quality: "HIGH", "MEDIUM", or "LOW"
        vs_benchmark: Variance from industry benchmark (%)
        trend: "IMPROVING", "STABLE", or "DECLINING"
    
    Returns:
        List of insight strings
    """
    insights = []
    
    # Margin quality insight
    if margin_quality == "HIGH":
        insights.append(f"Strong EBITDA margin of {margin*100:.1f}% indicates good operational efficiency")
    elif margin_quality == "MEDIUM":
        insights.append(f"Moderate EBITDA margin of {margin*100:.1f}% is typical for industry")
    else:
        insights.append(f"Low EBITDA margin of {margin*100:.1f}% suggests operational challenges")
    
    # Benchmark comparison
    if vs_benchmark > 20:
        insights.append(f"Outperforming industry by {vs_benchmark:.1f}% - competitive advantage")
    elif vs_benchmark < -20:
        insights.append(f"Underperforming industry by {abs(vs_benchmark):.1f}% - investigate causes")
    
    # Trend insight
    if trend == "DECLINING":
        insights.append("EBITDA trend is declining - monitor closely")
    elif trend == "IMPROVING":
        insights.append("EBITDA trend is improving - positive indicator")
    
    return insights
