"""Utility functions for market_sentinel."""

import logging
import sys
from typing import Optional
from config import LOG_FORMAT, LOG_LEVEL


def setup_logger(name: str) -> logging.Logger:
    """
    Configure and return a logger instance.
    
    Args:
        name: Logger name (typically __name__)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(LOG_FORMAT)
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(LOG_LEVEL)
    
    return logger


def validate_ticker(ticker: str) -> bool:
    """
    Validate ticker format.
    Allows international tickers like .NS, .BO, etc.
    """
    if not ticker or len(ticker.strip()) < 1:
        return False

    ticker = ticker.strip().upper()

    # Allow letters, numbers, dot, hyphen
    import re
    pattern = r'^[A-Z0-9\.\-]+$'

    return bool(re.match(pattern, ticker))


def format_currency(value: float, decimals: int = 2) -> str:
    """
    Format number as currency string.
    
    Args:
        value: Numeric value
        decimals: Number of decimal places
    
    Returns:
        Formatted currency string
    """
    return f"${value:,.{decimals}f}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """
    Format number as percentage string.
    
    Args:
        value: Numeric value (0.5 = 50%)
        decimals: Number of decimal places
    
    Returns:
        Formatted percentage string
    """
    return f"{value * 100:.{decimals}f}%"


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default if division by zero.
    
    Args:
        numerator: Numerator value
        denominator: Denominator value
        default: Default value if denominator is 0
    
    Returns:
        Division result or default
    """
    if denominator == 0 or denominator is None:
        return default
    
    return numerator / denominator
