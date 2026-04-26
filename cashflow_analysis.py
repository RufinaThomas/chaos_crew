"""Free cash flow and cash flow quality analysis module."""

import logging
from typing import Dict, Optional, Any, List
import numpy as np

from utils import setup_logger, safe_divide

logger = setup_logger(__name__)


# ----------------------------
# Cash Flow Analysis Constants
# ----------------------------

FCF_QUALITY_HIGH = 0.7  # > 70% of net income = HIGH quality
FCF_QUALITY_MEDIUM = 0.4  # > 40% of net income = MEDIUM quality

CASH_CONVERSION_RATIO_HIGH = 0.8  # > 80% conversion = HIGH quality
CASH_CONVERSION_RATIO_MEDIUM = 0.5  # > 50% conversion = MEDIUM quality

OPERATING_CASH_FLOW_SAFETY_MARGIN = 1.5  # OCF should be > 1.5x capital expenditure


# ----------------------------
# Free Cash Flow Calculation
# ----------------------------

def calculate_free_cash_flow(
    operating_cash_flow: Optional[float],
    capital_expenditure: Optional[float]
) -> Optional[float]:
    """
    Calculate Free Cash Flow (FCF).
    
    FCF = Operating Cash Flow - Capital Expenditure
    
    Args:
        operating_cash_flow: Cash generated from operations
        capital_expenditure: Cash spent on capex (infrastructure, equipment)
    
    Returns:
        Free cash flow value or None if invalid inputs
    
    Raises:
        None - Returns None on invalid inputs instead
    
    Example:
        >>> calculate_free_cash_flow(100, 30)
        70.0
    """
    if operating_cash_flow is None or capital_expenditure is None:
        logger.warning("Operating cash flow or capex is None")
        return None
    
    try:
        fcf = operating_cash_flow - capital_expenditure
        logger.debug(f"FCF calculated: ${fcf:.2f}M (OCF: ${operating_cash_flow:.2f}M, CapEx: ${capital_expenditure:.2f}M)")
        return fcf
    
    except Exception as e:
        logger.error(f"Error calculating free cash flow: {e}")
        return None


# ----------------------------
# Cash Flow Analysis
# ----------------------------

def analyze_cashflow(
    operating_cash_flow: Optional[float],
    capital_expenditure: Optional[float],
    net_income: Optional[float],
    revenue: Optional[float],
    historical_fcf: Optional[List[float]] = None,
    industry: str = "DEFAULT"
) -> Optional[Dict[str, Any]]:
    """
    Comprehensive cash flow analysis including FCF, quality, and sustainability.
    
    Args:
        operating_cash_flow: Operating cash flow (from operations)
        capital_expenditure: Capital expenditure (investments)
        net_income: Net income (profit)
        revenue: Total revenue
        historical_fcf: List of historical FCF values for trend analysis
        industry: Industry sector for context
    
    Returns:
        Dictionary with analysis results:
        {
            "free_cash_flow": float,
            "fcf_margin": float,  # FCF as % of revenue
            "cash_quality": str,  # "HIGH", "MEDIUM", "LOW"
            "cash_conversion_ratio": float,  # OCF / Net Income
            "capex_intensity": float,  # CapEx as % of revenue
            "fcf_trend": str,  # "IMPROVING", "STABLE", "DECLINING"
            "sustainability_score": float,  # 0-100
            "risk_score": float,  # 0-100
            "insights": [str]
        }
        Returns None on critical errors
    
    Example:
        >>> result = analyze_cashflow(100, 30, 80, 500)
        >>> result["cash_quality"]
        "HIGH"
    """
    if operating_cash_flow is None or capital_expenditure is None or net_income is None:
        logger.error("Missing required cash flow parameters")
        return None
    
    try:
        # Calculate free cash flow
        fcf = calculate_free_cash_flow(operating_cash_flow, capital_expenditure)
        if fcf is None:
            return None
        
        # Calculate FCF margin (FCF as % of revenue)
        fcf_margin = None
        if revenue is not None and revenue > 0:
            fcf_margin = safe_divide(fcf, revenue, default=None)
        
        # Calculate cash conversion ratio (OCF / Net Income)
        cash_conversion = None
        if net_income is not None and net_income > 0:
            cash_conversion = safe_divide(operating_cash_flow, net_income, default=None)
        
        # Determine cash quality
        cash_quality = _assess_cash_quality(
            cash_conversion,
            fcf_margin
        )
        
        # Calculate CapEx intensity (CapEx / Revenue)
        capex_intensity = None
        if revenue is not None and revenue > 0:
            capex_intensity = safe_divide(capital_expenditure, revenue, default=None)
        
        # Analyze FCF trend
        fcf_trend = "STABLE"
        if historical_fcf and len(historical_fcf) > 1:
            fcf_trend = _analyze_fcf_trend(historical_fcf)
        
        # Calculate sustainability score
        sustainability_score = _calculate_sustainability_score(
            fcf,
            operating_cash_flow,
            capital_expenditure,
            net_income
        )
        
        # Calculate risk score
        risk_score = _calculate_cashflow_risk_score(
            fcf,
            cash_quality,
            capex_intensity,
            fcf_trend
        )
        
        # Generate insights
        insights = _generate_cashflow_insights(
            fcf,
            fcf_margin,
            cash_quality,
            cash_conversion,
            capex_intensity,
            fcf_trend
        )
        
        analysis = {
            "free_cash_flow": round(fcf, 2),
            "fcf_margin": round(fcf_margin * 100, 2) if fcf_margin is not None else None,
            "cash_quality": cash_quality,
            "cash_conversion_ratio": round(cash_conversion, 2) if cash_conversion is not None else None,
            "capex_intensity": round(capex_intensity * 100, 2) if capex_intensity is not None else None,
            "fcf_trend": fcf_trend,
            "sustainability_score": round(sustainability_score, 2),
            "risk_score": round(risk_score, 2),
            "insights": insights
        }
        
        logger.info(f"Cash flow analysis completed: {cash_quality} quality")
        return analysis
    
    except Exception as e:
        logger.error(f"Error in cash flow analysis: {e}")
        return None


# ----------------------------
# TODO: Cash Flow Quality Scoring
# ----------------------------

def calculate_cash_quality_score(
    operating_cash_flow: Optional[float],
    net_income: Optional[float],
    accounts_receivable_change: Optional[float] = None,
    inventory_change: Optional[float] = None
) -> Optional[float]:
    """
    Calculate comprehensive cash flow quality score (0-100, higher = better).
    
    Analyzes quality of earnings and working capital changes.
    
    Args:
        operating_cash_flow: Operating cash flow
        net_income: Net income (profit)
        accounts_receivable_change: Change in A/R (negative = quality concern)
        inventory_change: Change in inventory (negative = quality concern)
    
    Returns:
        Quality score (0-100) or None if invalid
    
    TODO:
        - Implement working capital quality metrics
        - Add accrual quality analysis
        - Consider seasonality adjustments
        - Compare OCF to net income stability
        - Add accounts payable deferral analysis
    """
    if operating_cash_flow is None or net_income is None:
        logger.warning("Missing OCF or net income for quality score")
        return None
    
    try:
        score = 50  # Base score
        
        # Core quality: OCF vs Net Income
        if net_income > 0:
            ratio = safe_divide(operating_cash_flow, net_income, default=0)
            if ratio > FCF_QUALITY_HIGH:
                score += 25
            elif ratio > FCF_QUALITY_MEDIUM:
                score += 15
            elif ratio > 0.2:
                score += 5
            else:
                score -= 20
        
        # TODO: Add working capital quality penalties
        # if accounts_receivable_change > 0:  # Growing A/R is negative signal
        #     score -= 10
        
        return max(0, min(100, score))
    
    except Exception as e:
        logger.error(f"Error calculating cash quality score: {e}")
        return None


# ----------------------------
# Helper Functions
# ----------------------------

def _assess_cash_quality(
    cash_conversion: Optional[float],
    fcf_margin: Optional[float]
) -> str:
    """
    Assess overall cash flow quality.
    
    Args:
        cash_conversion: OCF / Net Income ratio
        fcf_margin: FCF as % of revenue
    
    Returns:
        "HIGH", "MEDIUM", or "LOW"
    """
    quality_score = 0
    
    if cash_conversion is not None:
        if cash_conversion >= FCF_QUALITY_HIGH:
            quality_score += 2
        elif cash_conversion >= FCF_QUALITY_MEDIUM:
            quality_score += 1
    
    if fcf_margin is not None:
        if fcf_margin >= 0.15:  # > 15% margin
            quality_score += 2
        elif fcf_margin >= 0.05:  # > 5% margin
            quality_score += 1
    
    if quality_score >= 3:
        return "HIGH"
    elif quality_score >= 1:
        return "MEDIUM"
    else:
        return "LOW"


def _analyze_fcf_trend(
    historical_fcf: List[float]
) -> str:
    """
    Analyze FCF trend from historical data.
    
    Args:
        historical_fcf: List of historical FCF values
    
    Returns:
        "IMPROVING", "STABLE", or "DECLINING"
    
    TODO:
        - Use linear regression for trend line
        - Calculate trend strength/confidence
        - Handle volatile FCF patterns
    """
    if not historical_fcf or len(historical_fcf) < 2:
        return "STABLE"
    
    try:
        recent = np.mean(historical_fcf[-3:]) if len(historical_fcf) >= 3 else historical_fcf[-1]
        older = np.mean(historical_fcf[0:3]) if len(historical_fcf) >= 3 else historical_fcf[0]
        
        if recent > older * 1.15:
            return "IMPROVING"
        elif recent < older * 0.85:
            return "DECLINING"
        else:
            return "STABLE"
    
    except Exception as e:
        logger.error(f"Error analyzing FCF trend: {e}")
        return "STABLE"


def _calculate_sustainability_score(
    fcf: float,
    operating_cash_flow: float,
    capital_expenditure: float,
    net_income: float
) -> float:
    """
    Calculate FCF sustainability score (0-100, higher = more sustainable).
    
    Args:
        fcf: Free cash flow
        operating_cash_flow: Operating cash flow
        capital_expenditure: Capital expenditure
        net_income: Net income
    
    Returns:
        Sustainability score (0-100)
    """
    score = 50  # Base score
    
    # Positive FCF is essential
    if fcf > 0:
        score += 20
    elif fcf < 0:
        score -= 30
    
    # OCF should cover CapEx comfortably
    capex_coverage = safe_divide(operating_cash_flow, capital_expenditure, default=0)
    if capex_coverage >= OPERATING_CASH_FLOW_SAFETY_MARGIN:
        score += 15
    elif capex_coverage >= 1.0:
        score += 5
    else:
        score -= 25
    
    # OCF should be close to or exceed net income
    ocf_quality = safe_divide(operating_cash_flow, net_income, default=0)
    if ocf_quality >= 0.8:
        score += 15
    elif ocf_quality >= 0.5:
        score += 5
    
    return max(0, min(100, score))


def _calculate_cashflow_risk_score(
    fcf: float,
    cash_quality: str,
    capex_intensity: Optional[float],
    fcf_trend: str
) -> float:
    """
    Calculate cash flow risk score (0-100, higher = more risk).
    
    Args:
        fcf: Free cash flow
        cash_quality: "HIGH", "MEDIUM", or "LOW"
        capex_intensity: CapEx as % of revenue
        fcf_trend: "IMPROVING", "STABLE", or "DECLINING"
    
    Returns:
        Risk score (0-100)
    """
    risk = 50  # Base risk
    
    # FCF sign and magnitude
    if fcf < 0:
        risk += 30
    elif fcf > 0:
        risk -= 15
    
    # Cash quality component
    if cash_quality == "HIGH":
        risk -= 15
    elif cash_quality == "LOW":
        risk += 25
    
    # CapEx intensity (high intensity = reinvestment, lower immediate risk)
    if capex_intensity is not None:
        if capex_intensity > 0.15:  # > 15% of revenue
            risk += 10
        elif capex_intensity < 0.05:  # < 5% might mean underinvestment
            risk += 5
    
    # Trend component
    if fcf_trend == "DECLINING":
        risk += 15
    elif fcf_trend == "IMPROVING":
        risk -= 10
    
    return max(0, min(100, risk))


def _generate_cashflow_insights(
    fcf: float,
    fcf_margin: Optional[float],
    cash_quality: str,
    cash_conversion: Optional[float],
    capex_intensity: Optional[float],
    fcf_trend: str
) -> List[str]:
    """
    Generate human-readable cash flow insights.
    
    Args:
        fcf: Free cash flow
        fcf_margin: FCF as % of revenue
        cash_quality: "HIGH", "MEDIUM", or "LOW"
        cash_conversion: OCF / Net Income
        capex_intensity: CapEx as % of revenue
        fcf_trend: "IMPROVING", "STABLE", or "DECLINING"
    
    Returns:
        List of insight strings
    """
    insights = []
    
    # FCF sign
    if fcf > 0:
        insights.append(f"Positive FCF of ${fcf:.2f}M indicates strong cash generation")
    else:
        insights.append(f"Negative FCF of ${fcf:.2f}M - company is consuming cash, monitor closely")
    
    # Margin insight
    if fcf_margin is not None:
        if fcf_margin > 0.15:
            insights.append(f"Healthy FCF margin of {fcf_margin*100:.1f}% shows strong cash retention")
        elif fcf_margin > 0.05:
            insights.append(f"Moderate FCF margin of {fcf_margin*100:.1f}% is acceptable")
        else:
            insights.append(f"Low FCF margin of {fcf_margin*100:.1f}% limits financial flexibility")
    
    # Cash quality
    if cash_quality == "HIGH":
        insights.append("High-quality cash flow - operating cash exceeds net income significantly")
    elif cash_quality == "LOW":
        insights.append("Low-quality cash flow - investigate accruals and working capital changes")
    
    # CapEx intensity
    if capex_intensity is not None:
        insights.append(f"CapEx intensity of {capex_intensity*100:.1f}% of revenue - {'high reinvestment' if capex_intensity > 0.15 else 'moderate maintenance'}")
    
    # Trend
    if fcf_trend == "DECLINING":
        insights.append("FCF trend is declining - potential liquidity concerns ahead")
    elif fcf_trend == "IMPROVING":
        insights.append("FCF trend is improving - positive momentum in cash generation")
    
    return insights
