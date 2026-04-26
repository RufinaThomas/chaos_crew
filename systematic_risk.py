"""Systematic risk analysis module for market beta and CAPM calculations."""

import logging
from typing import Dict, Optional, Any, Tuple
import numpy as np
import pandas as pd

from utils import setup_logger, safe_divide

logger = setup_logger(__name__)


# ----------------------------
# Risk Analysis Constants
# ----------------------------

RISK_FREE_RATE = 0.035  # 3.5% typical long-term risk-free rate
MARKET_RISK_PREMIUM = 0.06  # 6% typical market risk premium

BETA_LOW_THRESHOLD = 0.8  # Beta < 0.8 = LOW systematic risk
BETA_HIGH_THRESHOLD = 1.3  # Beta > 1.3 = HIGH systematic risk

BETA_STABILITY_THRESHOLD = 0.2  # Beta change > 20% = unstable


# ----------------------------
# Beta Calculation
# ----------------------------

def calculate_beta(
    stock_returns: pd.Series,
    market_returns: pd.Series
) -> Optional[float]:
    """
    Calculate stock beta relative to market using linear regression.
    
    Beta = Covariance(Stock Returns, Market Returns) / Variance(Market Returns)
    
    Represents systematic risk - how much stock moves relative to market.
    - Beta < 1: Moves less than market (defensive)
    - Beta = 1: Moves with market
    - Beta > 1: Moves more than market (aggressive)
    
    Args:
        stock_returns: Series of stock returns (decimals, e.g., 0.02 = 2%)
        market_returns: Series of market returns (same period)
    
    Returns:
        Beta coefficient or None if invalid inputs
    
    Example:
        >>> beta = calculate_beta(stock_returns, market_returns)
        >>> # Interpretation: beta of 1.2 = stock 20% more volatile than market
    
    TODO:
        - Handle data alignment and missing values
        - Test with different time periods (monthly, daily)
        - Validate statistical significance
    """
    if stock_returns is None or market_returns is None:
        logger.warning("Stock returns or market returns is None")
        return None
    
    if len(stock_returns) < 2 or len(market_returns) < 2:
        logger.warning("Insufficient return data for beta calculation")
        return None
    
    try:
        # Convert to numpy arrays for proper np.cov handling
        stock_returns_arr = np.asarray(stock_returns).flatten()
        market_returns_arr = np.asarray(market_returns).flatten()
        
        # Ensure series are aligned
        if len(stock_returns_arr) != len(market_returns_arr):
            logger.warning(f"Misaligned return series: {len(stock_returns_arr)} vs {len(market_returns_arr)}")
            return None
        
        # Calculate covariance and variance
        # np.cov expects each row to be a variable
        covariance_matrix = np.cov(stock_returns_arr, market_returns_arr)
        covariance = covariance_matrix[0, 1]
        market_variance = covariance_matrix[1, 1]
        
        if market_variance == 0:
            logger.warning("Market variance is zero - cannot calculate beta")
            return None
        
        beta = covariance / market_variance
        
        # Sanity check: beta should typically be between 0 and 3
        if not (0 <= beta <= 3):
            logger.warning(f"Beta outside typical range: {beta}")
        
        logger.debug(f"Beta calculated: {beta:.3f}")
        return float(beta)
    
    except Exception as e:
        logger.error(f"Error calculating beta: {e}")
        return None


# ----------------------------
# Systematic Risk Analysis
# ----------------------------

def analyze_systematic_risk(
    stock_returns: pd.Series,
    market_returns: pd.Series,
    volatility: Optional[float] = None,
    risk_free_rate: float = RISK_FREE_RATE,
    market_risk_premium: float = MARKET_RISK_PREMIUM
) -> Optional[Dict[str, Any]]:
    """
    Comprehensive systematic risk analysis including beta, CAPM, and risk scoring.
    
    Args:
        stock_returns: Historical stock returns (daily, monthly, etc.)
        market_returns: Historical market returns (same period as stock)
        volatility: Stock volatility (optional, calculated if not provided)
        risk_free_rate: Risk-free rate for CAPM (default 3.5%)
        market_risk_premium: Expected market risk premium (default 6%)
    
    Returns:
        Dictionary with analysis results:
        {
            "beta": float,
            "risk_category": str,  # "LOW", "MEDIUM", "HIGH", "VERY_HIGH"
            "expected_return_capm": float,
            "total_volatility": float,
            "systematic_risk_component": float,  # Beta relative contribution
            "downside_beta": float,  # Beta in down markets (optional)
            "risk_score": float,  # 0-100
            "insights": [str]
        }
        Returns None on critical errors
    
    TODO:
        - Calculate downside beta separately
        - Rolling beta analysis
        - Regime-switching models
        - Conditional CAPM
    
    Example:
        >>> analysis = analyze_systematic_risk(stock_returns, market_returns)
        >>> analysis["risk_category"]
        "MEDIUM"
    """
    if stock_returns is None or market_returns is None:
        logger.error("Missing stock or market returns")
        return None
    
    try:
        # Calculate beta
        beta = calculate_beta(stock_returns, market_returns)
        if beta is None:
            return None
        
        # Determine risk category
        risk_category = _categorize_beta_risk(beta)
        
        # Calculate expected return using CAPM
        # E(R) = Rf + Beta * (Rm - Rf)
        expected_return = risk_free_rate + beta * market_risk_premium
        
        # Calculate total volatility if not provided
        if volatility is None:
            volatility = float(stock_returns.std() * np.sqrt(252))  # Annualize
        
        # Calculate systematic risk component (% of total risk explained by beta)
        systematic_component = _calculate_systematic_component(
            beta,
            stock_returns,
            market_returns
        )
        
        # Calculate downside beta (optional)
        downside_beta = _calculate_downside_beta(stock_returns, market_returns)
        
        # Calculate risk score
        risk_score = _calculate_systematic_risk_score(
            beta,
            volatility,
            systematic_component
        )
        
        # Generate insights
        insights = _generate_risk_insights(
            beta,
            risk_category,
            expected_return,
            volatility,
            risk_free_rate
        )
        
        analysis = {
            "beta": round(beta, 3),
            "risk_category": risk_category,
            "expected_return_capm": round(expected_return * 100, 2),
            "total_volatility": round(volatility * 100, 2),
            "systematic_risk_component": round(systematic_component * 100, 2),
            "downside_beta": round(downside_beta, 3) if downside_beta is not None else None,
            "risk_score": round(risk_score, 2),
            "insights": insights
        }
        
        logger.info(f"Systematic risk analysis completed: {risk_category} risk (beta={beta:.3f})")
        return analysis
    
    except Exception as e:
        logger.error(f"Error in systematic risk analysis: {e}")
        return None


# ----------------------------
# TODO: CAPM Risk Analysis
# ----------------------------

def calculate_required_return_capm(
    beta: float,
    risk_free_rate: float = RISK_FREE_RATE,
    market_risk_premium: float = MARKET_RISK_PREMIUM
) -> float:
    """
    Calculate required return using Capital Asset Pricing Model (CAPM).
    
    E(R) = Rf + Beta * (Rm - Rf)
    
    Where:
    - E(R) = Expected/Required return
    - Rf = Risk-free rate
    - Beta = Systematic risk coefficient
    - (Rm - Rf) = Market risk premium
    
    Args:
        beta: Stock beta
        risk_free_rate: Risk-free rate
        market_risk_premium: Expected market risk premium
    
    Returns:
        Required return as decimal (e.g., 0.10 = 10%)
    
    TODO:
        - Multi-factor CAPM (Fama-French)
        - Time-varying risk premium
        - Incorporate company-specific risk premium
        - Adjust for market conditions (crisis vs normal)
    """
    try:
        required_return = risk_free_rate + beta * market_risk_premium
        logger.debug(f"CAPM required return: {required_return*100:.2f}%")
        return required_return
    
    except Exception as e:
        logger.error(f"Error calculating CAPM return: {e}")
        return risk_free_rate  # Return risk-free rate as fallback


# ----------------------------
# Helper Functions
# ----------------------------

def _categorize_beta_risk(beta: float) -> str:
    """
    Categorize systematic risk based on beta.
    
    Args:
        beta: Beta coefficient
    
    Returns:
        Risk category: "LOW", "MEDIUM", "HIGH", or "VERY_HIGH"
    """
    if beta < BETA_LOW_THRESHOLD:
        return "LOW"
    elif beta < 1.0:
        return "MEDIUM"
    elif beta <= BETA_HIGH_THRESHOLD:
        return "MEDIUM"
    else:
        return "HIGH"


def _calculate_systematic_component(
    beta: float,
    stock_returns: pd.Series,
    market_returns: pd.Series
) -> float:
    """
    Calculate R-squared (systematic risk as % of total volatility).
    
    Args:
        beta: Beta coefficient
        stock_returns: Stock returns
        market_returns: Market returns
    
    Returns:
        R-squared value (0-1)
    """
    try:
        # Calculate R-squared using correlation
        correlation = stock_returns.corr(market_returns)
        r_squared = correlation ** 2
        return max(0, min(1, r_squared))
    
    except Exception as e:
        logger.error(f"Error calculating systematic component: {e}")
        return 0


def _calculate_downside_beta(
    stock_returns: pd.Series,
    market_returns: pd.Series,
    threshold: float = 0.0
) -> Optional[float]:
    """
    Calculate downside beta (beta only in down market periods).
    
    Measures sensitivity to negative market movements.
    
    Args:
        stock_returns: Stock returns
        market_returns: Market returns
        threshold: Return threshold to define "down" markets
    
    Returns:
        Downside beta or None if insufficient data
    
    TODO:
        - Refine down-market definition
        - Calculate upside beta for comparison
        - Statistical significance testing
    """
    try:
        if len(stock_returns) < 2 or len(market_returns) < 2:
            return None
        
        # Filter to down market periods
        down_periods = market_returns < threshold
        
        if down_periods.sum() < 2:
            logger.warning("Insufficient down-market periods for downside beta")
            return None
        
        down_stock_returns = stock_returns[down_periods]
        down_market_returns = market_returns[down_periods]
        
        # Calculate beta for down periods only
        downside_beta = calculate_beta(down_stock_returns, down_market_returns)
        return downside_beta
    
    except Exception as e:
        logger.error(f"Error calculating downside beta: {e}")
        return None


def _calculate_systematic_risk_score(
    beta: float,
    volatility: float,
    systematic_component: float
) -> float:
    """
    Calculate composite systematic risk score (0-100, higher = more risk).
    
    Args:
        beta: Beta coefficient
        volatility: Total volatility
        systematic_component: R-squared (% of risk explained by market)
    
    Returns:
        Risk score (0-100)
    """
    risk = 50  # Base score
    
    # Beta component (main driver of systematic risk)
    if beta < BETA_LOW_THRESHOLD:
        risk -= 15
    elif beta > BETA_HIGH_THRESHOLD:
        risk += 20
    else:
        risk += (beta - 1.0) * 15  # Normalize around beta=1
    
    # Volatility component
    if volatility > 0.40:  # > 40% annual volatility
        risk += 15
    elif volatility > 0.25:  # > 25% annual volatility
        risk += 10
    elif volatility < 0.15:  # < 15% annual volatility
        risk -= 10
    
    # Systematic component (how much risk is market-driven vs company-specific)
    if systematic_component > 0.7:  # High market correlation
        risk += 10
    elif systematic_component < 0.3:  # Low market correlation
        risk -= 10
    
    return max(0, min(100, risk))


def _generate_risk_insights(
    beta: float,
    risk_category: str,
    expected_return: float,
    volatility: float,
    risk_free_rate: float
) -> list:
    """
    Generate human-readable systematic risk insights.
    
    Args:
        beta: Beta coefficient
        risk_category: Risk category string
        expected_return: Expected return from CAPM
        volatility: Total volatility
        risk_free_rate: Risk-free rate
    
    Returns:
        List of insight strings
    """
    insights = []
    
    # Beta interpretation
    if beta < 1:
        insights.append(f"Beta of {beta:.2f} indicates defensive characteristics - moves less than market")
    elif beta > 1:
        insights.append(f"Beta of {beta:.2f} indicates aggressive characteristics - moves more than market")
    else:
        insights.append(f"Beta of {beta:.2f} - moves in line with market")
    
    # Risk category
    insights.append(f"{risk_category} systematic risk profile")
    
    # Expected return
    excess_return = (expected_return - risk_free_rate) * 100
    insights.append(f"CAPM expected return: {expected_return*100:.1f}% ({excess_return:.1f}% above risk-free rate)")
    
    # Volatility context
    if volatility > 0.35:
        insights.append(f"High volatility ({volatility*100:.1f}%) - significant price swings expected")
    elif volatility > 0.20:
        insights.append(f"Moderate volatility ({volatility*100:.1f}%) - typical for equities")
    else:
        insights.append(f"Low volatility ({volatility*100:.1f}%) - relatively stable price movements")
    
    return insights
