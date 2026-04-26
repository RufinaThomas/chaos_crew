"""Market risk analysis agent for M&A due diligence."""

import json
from typing import Dict, Optional, Any
import numpy as np
import pandas as pd
import yfinance as yf

from config import (
    INDUSTRY_PE_BENCHMARKS,
    HISTORICAL_PERIOD,
)

from valuation import (
    calculate_pe_ratio,
    calculate_volatility,
    calculate_hybrid_intrinsic_value,
    calculate_market_risk_score,
)

# Integrated analysis modules for comprehensive financial risk assessment
from ebitda_analysis import analyze_ebitda, calculate_ebitda_margin
from cashflow_analysis import analyze_cashflow, calculate_free_cash_flow
from systematic_risk import analyze_systematic_risk, calculate_beta

from utils import (
    setup_logger,
    validate_ticker,
    safe_divide,
)

logger = setup_logger(__name__)


class MarketAgent:
    """Agent for evaluating market risk of a company."""

    def __init__(self):
        self.company_data = {}

    def fetch_market_data(
        self,
        ticker: str
    ) -> Optional[Dict[str, Any]]:

        if not validate_ticker(ticker):
            logger.error(f"Invalid ticker {ticker}")
            return None

        ticker = ticker.strip().upper()

        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            market_data = {
                "ticker": ticker,
                "company_name": info.get(
                    "longName",
                    "Unknown"
                ),
                "current_price": info.get(
                    "currentPrice"
                ),
                "eps": info.get(
                    "trailingEps"
                ),
                "market_cap": info.get(
                    "marketCap"
                ),
                "pe_ratio_reported": info.get(
                    "trailingPE"
                ),
                # Financial statement data for advanced analysis
                "ebitda": info.get("ebitda"),
                "total_revenue": info.get(
                    "totalRevenue"
                ),
                "net_income": None,  # Will be extracted from income statement
                # Cash flow fields - will be populated from cashflow statement
                "operating_cash_flow": None,
                "capital_expenditure": None,
            }


            # --------- Fetch net income from income statement ---------
            try:
                income_stmt = stock.income_stmt
                
                if income_stmt is not None and not income_stmt.empty:
                    most_recent_period = income_stmt.columns[0]
                    
                    # Extract Net Income
                    if "Net Income" in income_stmt.index:
                        ni_value = income_stmt.loc[
                            "Net Income",
                            most_recent_period
                        ]
                        if ni_value is not None and not pd.isna(ni_value):
                            market_data["net_income"] = float(ni_value)
                            logger.debug(
                                f"Net income extracted for {ticker}"
                            )
            
            except Exception as e:
                logger.debug(
                    f"Net income extraction skipped for {ticker}: {e}"
                )


            # --------- Fetch accurate cash flow data ---------
            try:
                cashflow_df = stock.cashflow
                
                if cashflow_df is None or cashflow_df.empty:
                    logger.warning(
                        f"Cashflow statement unavailable for {ticker}"
                    )
                else:
                    # Use most recent column (index 0)
                    most_recent_period = cashflow_df.columns[0]
                    
                    # Extract Operating Cash Flow
                    if "Operating Cash Flow" in cashflow_df.index:
                        ocf_value = cashflow_df.loc[
                            "Operating Cash Flow",
                            most_recent_period
                        ]
                        if ocf_value is not None and not pd.isna(ocf_value):
                            market_data["operating_cash_flow"] = float(ocf_value)
                    
                    # Extract Capital Expenditures
                    if "Capital Expenditure" in cashflow_df.index:
                        capex_value = cashflow_df.loc[
                            "Capital Expenditure",
                            most_recent_period
                        ]
                        if capex_value is not None and not pd.isna(capex_value):
                            market_data["capital_expenditure"] = float(capex_value)
                    
                    # Log success if we got at least one value
                    if (market_data["operating_cash_flow"] is not None or 
                        market_data["capital_expenditure"] is not None):
                        logger.info(
                            f"Cashflow data fetched for {ticker}"
                        )
                    else:
                        logger.warning(
                            f"Required cashflow fields not found for {ticker}"
                        )
            
            except Exception as e:
                logger.warning(
                    f"Cashflow fetch failed for {ticker}: {e}"
                )

            hist = stock.history(
                period=HISTORICAL_PERIOD
            )

            if hist.empty or len(hist) < 2:
                logger.warning(
                    f"Insufficient history for {ticker}"
                )
                return None

            market_data["historical_prices"] = hist["Close"]

            logger.info(
                f"Successfully fetched data for {ticker}"
            )

            return market_data

        except Exception as e:
            logger.error(
                f"Data fetch error {ticker}: {e}"
            )
            return None


    def fetch_market_returns(self) -> Optional[pd.Series]:
        """
        Fetch S&P 500 market returns for systematic risk analysis (beta calculation).
        
        Returns:
            Series of market returns or None if failed
        """
        try:
            market_data = yf.download(
                "^GSPC",
                period=HISTORICAL_PERIOD,
                progress=False
            )
            
            if market_data.empty:
                logger.warning("Failed to fetch market data")
                return None
            
            market_returns = market_data["Close"].pct_change()
            logger.debug("Market returns fetched successfully")
            return market_returns
        
        except Exception as e:
            logger.error(f"Error fetching market returns: {e}")
            return None


    def analyze_market_risk(
        self,
        ticker: str,
        industry: str = "AUTO"
    ) -> Optional[Dict[str, Any]]:

        market_data = self.fetch_market_data(
            ticker
        )

        if market_data is None:
            return None

        ticker = market_data["ticker"]

        current_price = market_data.get(
            "current_price"
        )

        eps = market_data.get(
            "eps"
        )

        if current_price is None or current_price <= 0:
            return None


        # -------------------------
        # Metrics
        # -------------------------

        pe_ratio = calculate_pe_ratio(
            current_price,
            eps
        )

        volatility = calculate_volatility(
            market_data.get(
                "historical_prices"
            )
        )


        # -------------------------
        # Hybrid intrinsic value
        # -------------------------

        intrinsic_value = None

        if eps and eps > 0:

            intrinsic_value = (
                calculate_hybrid_intrinsic_value(
                    current_eps=eps,
                    industry=industry
                )
            )


        # -------------------------
        # Valuation gap
        # -------------------------

        valuation_gap_percent = 0.0

        if intrinsic_value and intrinsic_value > 0:

            valuation_gap_percent = (
                (
                    current_price -
                    intrinsic_value
                )
                /
                intrinsic_value
            ) * 100


        industry_pe = INDUSTRY_PE_BENCHMARKS.get(
            industry.upper(),
            INDUSTRY_PE_BENCHMARKS["DEFAULT"]
        )


        # -------------------------
        # Valuation Risk Score
        # -------------------------

        valuation_risk_score = calculate_market_risk_score(
            valuation_gap_percent=abs(
                valuation_gap_percent
            ),
            volatility=volatility,
            pe_ratio=pe_ratio,
            industry_pe=industry_pe
        )


        # -------------------------
        # EBITDA Analysis
        # -------------------------

        ebitda_analysis = None
        ebitda_risk_score = 50.0  # Default neutral risk
        
        try:
            ebitda = market_data.get("ebitda")
            revenue = market_data.get("total_revenue")
            
            if ebitda is not None and revenue is not None:
                ebitda_analysis = analyze_ebitda(
                    ebitda=ebitda,
                    revenue=revenue,
                    industry=industry
                )
                
                if ebitda_analysis is not None:
                    ebitda_risk_score = ebitda_analysis.get(
                        "risk_score",
                        50.0
                    )
                    logger.info(
                        f"EBITDA analysis: "
                        f"{ebitda_analysis.get('margin_quality')} quality, "
                        f"Risk: {ebitda_risk_score}"
                    )
            else:
                logger.warning(
                    f"EBITDA data unavailable for {ticker}"
                )
        
        except Exception as e:
            logger.error(f"EBITDA analysis failed: {e}")


        # -------------------------
        # Cash Flow Analysis
        # -------------------------

        cashflow_analysis = None
        cashflow_risk_score = 50.0  # Default neutral risk
        
        try:
            ocf = market_data.get("operating_cash_flow")
            capex = market_data.get("capital_expenditure")
            net_income = market_data.get("net_income")
            revenue = market_data.get("total_revenue")
            
            if (ocf is not None and capex is not None and 
                net_income is not None and revenue is not None):
                
                cashflow_analysis = analyze_cashflow(
                    operating_cash_flow=ocf,
                    capital_expenditure=capex,
                    net_income=net_income,
                    revenue=revenue,
                    industry=industry
                )
                
                if cashflow_analysis is not None:
                    cashflow_risk_score = cashflow_analysis.get(
                        "risk_score",
                        50.0
                    )
                    logger.info(
                        f"Cash flow analysis: "
                        f"{cashflow_analysis.get('cash_quality')} quality, "
                        f"Risk: {cashflow_risk_score}"
                    )
            else:
                logger.warning(
                    f"Cash flow data unavailable for {ticker}"
                )
        
        except Exception as e:
            logger.error(f"Cash flow analysis failed: {e}")


        # -------------------------
        # Systematic Risk Analysis (Beta/CAPM)
        # -------------------------

        systematic_risk_analysis = None
        systematic_risk_score = 50.0  # Default neutral risk
        
        try:
            stock_prices = market_data.get(
                "historical_prices"
            )
            
            if stock_prices is not None and len(stock_prices) > 1:
                stock_returns = stock_prices.pct_change().dropna()
                
                market_returns = self.fetch_market_returns()
                
                if market_returns is not None and len(market_returns) > 1:
                    market_returns = market_returns.dropna()
                    
                    # Align returns series by taking the minimum length
                    min_len = min(len(stock_returns), len(market_returns))
                    
                    if min_len > 1:
                        stock_returns = stock_returns.iloc[-min_len:]
                        market_returns = market_returns.iloc[-min_len:]
                        
                        # Reset indices to ensure alignment
                        stock_returns = stock_returns.reset_index(drop=True)
                        market_returns = market_returns.reset_index(drop=True)
                        
                        systematic_risk_analysis = analyze_systematic_risk(
                            stock_returns=stock_returns,
                            market_returns=market_returns,
                            volatility=volatility
                        )
                        
                        if systematic_risk_analysis is not None:
                            systematic_risk_score = systematic_risk_analysis.get(
                                "risk_score",
                                50.0
                            )
                            logger.info(
                                f"Systematic risk analysis: "
                                f"Beta={systematic_risk_analysis.get('beta')}, "
                                f"Risk: {systematic_risk_score}"
                            )
                    else:
                        logger.warning(
                            f"Insufficient aligned returns data for systematic risk"
                        )
                else:
                    logger.warning(
                        f"Market returns unavailable for systematic risk"
                    )
            else:
                logger.warning(
                    f"Insufficient stock price history for systematic risk"
                )
        
        except Exception as e:
            logger.error(f"Systematic risk analysis failed: {e}")


        # -------------------------
        # Composite Acquisition Risk Score
        # -------------------------

        weights = {
            "valuation": 0.30,
            "ebitda": 0.25,
            "cashflow": 0.30,
            "systematic": 0.15
        }

        composite_risk_score = (
            (valuation_risk_score * weights["valuation"]) +
            (ebitda_risk_score * weights["ebitda"]) +
            (cashflow_risk_score * weights["cashflow"]) +
            (systematic_risk_score * weights["systematic"])
        )

        logger.info(
            f"Composite risk score: {composite_risk_score:.2f} "
            f"(valuation: {valuation_risk_score:.1f}, "
            f"ebitda: {ebitda_risk_score:.1f}, "
            f"cashflow: {cashflow_risk_score:.1f}, "
            f"systematic: {systematic_risk_score:.1f})"
        )


        # -------------------------
        # Valuation Discount Recommendation
        # -------------------------

        valuation_discount_percent = 0.0
        
        if composite_risk_score < 30:
            valuation_discount_percent = 0  # Premium possible
        elif composite_risk_score < 45:
            valuation_discount_percent = 5
        elif composite_risk_score < 60:
            valuation_discount_percent = 15
        elif composite_risk_score < 75:
            valuation_discount_percent = 25
        else:
            valuation_discount_percent = 35

        suggested_acquisition_price = (
            current_price * 
            (1 - valuation_discount_percent / 100)
        )


        # -------------------------
        # Bubble classification
        # -------------------------

        if composite_risk_score >= 70:
            bubble_risk = "VERY_HIGH"

        elif composite_risk_score >= 60:
            bubble_risk = "HIGH"

        elif composite_risk_score >= 45:
            bubble_risk = "MEDIUM"

        else:
            bubble_risk = "LOW"


        # -------------------------
        # Results
        # -------------------------

        results = {
            "company":
                market_data.get(
                    "company_name",
                    ticker
                ),

            "ticker":
                ticker,

            "current_price":
                round(
                    current_price,
                    2
                ),

            # --------- Original Valuation Section ---------
            "valuation_analysis": {
                "pe_ratio":
                    round(
                        pe_ratio,
                        2
                    ) if pe_ratio else None,

                "industry_pe_avg":
                    industry_pe,

                "intrinsic_value":
                    round(
                        intrinsic_value,
                        2
                    ) if intrinsic_value else None,

                "valuation_gap_percent":
                    round(
                        valuation_gap_percent,
                        2
                    ),

                "volatility_annual":
                    round(
                        volatility * 100,
                        2
                    ) if volatility else None,

                "valuation_risk_score":
                    round(valuation_risk_score, 2)
            },

            # --------- EBITDA Analysis Section ---------
            "ebitda_analysis": 
                {
                    "margin_percent": round(
                        ebitda_analysis.get("ebitda_margin", 0), 2
                    ) if ebitda_analysis else None,
                    "quality": ebitda_analysis.get(
                        "margin_quality"
                    ) if ebitda_analysis else "UNKNOWN",
                    "vs_industry_benchmark": round(
                        ebitda_analysis.get("vs_industry_benchmark", 0), 2
                    ) if ebitda_analysis else None,
                    "risk_score": round(ebitda_risk_score, 2)
                }
                if ebitda_analysis else None,

            # --------- Cash Flow Analysis Section ---------
            "cashflow_analysis":
                {
                    "free_cash_flow": round(
                        cashflow_analysis.get("free_cash_flow", 0), 2
                    ) if cashflow_analysis else None,
                    "fcf_margin_percent": round(
                        cashflow_analysis.get("fcf_margin", 0), 2
                    ) if cashflow_analysis else None,
                    "quality": cashflow_analysis.get(
                        "cash_quality"
                    ) if cashflow_analysis else "UNKNOWN",
                    "sustainability_score": round(
                        cashflow_analysis.get("sustainability_score", 0), 2
                    ) if cashflow_analysis else None,
                    "risk_score": round(cashflow_risk_score, 2)
                }
                if cashflow_analysis else None,

            # --------- Systematic Risk Analysis Section ---------
            "systematic_risk_analysis":
                {
                    "beta": round(
                        systematic_risk_analysis.get("beta", 0), 3
                    ) if systematic_risk_analysis else None,
                    "capm_expected_return_percent": round(
                        systematic_risk_analysis.get("expected_return_capm", 0), 2
                    ) if systematic_risk_analysis else None,
                    "risk_category": systematic_risk_analysis.get(
                        "risk_category"
                    ) if systematic_risk_analysis else "UNKNOWN",
                    "risk_score": round(systematic_risk_score, 2)
                }
                if systematic_risk_analysis else None,

            # --------- Composite Acquisition Risk ---------
            "acquisition_metrics": {
                "composite_risk_score": round(
                    composite_risk_score, 2
                ),
                "risk_classification": bubble_risk,
                "suggested_valuation_discount_percent": round(
                    valuation_discount_percent, 2
                ),
                "suggested_acquisition_price": round(
                    suggested_acquisition_price, 2
                )
            },

            # --------- Risk Component Weights ---------
            "risk_score_components": {
                "valuation_component": round(
                    valuation_risk_score * weights["valuation"], 2
                ),
                "ebitda_component": round(
                    ebitda_risk_score * weights["ebitda"], 2
                ),
                "cashflow_component": round(
                    cashflow_risk_score * weights["cashflow"], 2
                ),
                "systematic_component": round(
                    systematic_risk_score * weights["systematic"], 2
                )
            }
        }

        self.company_data = results

        logger.info(
            f"{ticker} comprehensive analysis complete. "
            f"Composite Risk Score: {composite_risk_score:.2f}. "
            f"Suggested Discount: {valuation_discount_percent}%"
        )

        return results


    def get_analysis_json(self) -> str:

        if not self.company_data:
            return json.dumps(
                {
                    "error":
                    "No analysis available"
                }
            )

        return json.dumps(
            self.company_data,
            indent=2
        )


def compare_two_companies(
    ticker1: str,
    ticker2: str,
    industry: str = "AUTO"
) -> Dict[str, Any]:
    """
    Compare two companies based on comprehensive risk analysis.
    
    Args:
        ticker1: First stock ticker
        ticker2: Second stock ticker
        industry: Industry sector for benchmarking
    
    Returns:
        Dictionary comparing both companies with recommendation
    """
    agent = MarketAgent()

    a1 = agent.analyze_market_risk(
        ticker1,
        industry
    )

    a2 = agent.analyze_market_risk(
        ticker2,
        industry
    )

    if a1 is None or a2 is None:
        return {
            "error": "comparison failed"
        }

    # Extract composite risk scores from new structure
    score1 = a1.get("acquisition_metrics", {}).get(
        "composite_risk_score",
        50
    )
    score2 = a2.get("acquisition_metrics", {}).get(
        "composite_risk_score",
        50
    )

    if score1 < score2:
        safer = a1
        riskier = a2
        margin = score2 - score1
    else:
        safer = a2
        riskier = a1
        margin = score1 - score2


    return {

        "company_1": {
            "ticker": a1["ticker"],
            "name": a1["company"],
            "composite_risk_score": score1,
            "risk_classification": a1.get(
                "acquisition_metrics", {}
            ).get("risk_classification", "UNKNOWN"),
        },

        "company_2": {
            "ticker": a2["ticker"],
            "name": a2["company"],
            "composite_risk_score": score2,
            "risk_classification": a2.get(
                "acquisition_metrics", {}
            ).get("risk_classification", "UNKNOWN"),
        },

        "recommendation": {
            "safer_investment":
                safer["ticker"],

            "risk_margin":
                round(margin, 2),

            "safer_company_discount": round(
                safer.get("acquisition_metrics", {}).get(
                    "suggested_valuation_discount_percent",
                    0
                ),
                2
            ),

            "riskier_company_discount": round(
                riskier.get("acquisition_metrics", {}).get(
                    "suggested_valuation_discount_percent",
                    0
                ),
                2
            ),

            "reason":
                f'{safer["ticker"]} has lower composite risk score '
                f'({score1:.1f} vs {score2:.1f})'
        }

    }