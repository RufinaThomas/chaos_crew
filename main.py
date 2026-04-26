"""Main entry point for market_sentinel M&A due diligence system."""

import argparse
import json
import sys

from market_agent import (
    MarketAgent,
    compare_two_companies
)

from utils import setup_logger

logger = setup_logger(__name__)


def main():

    parser = argparse.ArgumentParser(
        description=
        "Market Sentinel - AI M&A Due Diligence System",

        formatter_class=
        argparse.RawDescriptionHelpFormatter,

        epilog="""
Examples:

python main.py --ticker TSLA
python main.py --ticker AAPL --industry TECH
python main.py --compare TSLA GOOGL
"""
    )


    parser.add_argument(
        "--ticker",
        type=str,
        help="Ticker symbol"
    )


    # -------------------------
    # CHANGED DEFAULT TO AUTO
    # -------------------------
    parser.add_argument(
        "--industry",
        type=str,

        default="AUTO",

        choices=[
            "AUTO",
            "TECH",
            "FINANCE",
            "HEALTHCARE",
            "ENERGY",
            "DEFAULT"
        ],

        help="Industry sector"
    )


    parser.add_argument(
        "--compare",
        nargs=2,
        metavar=("TICKER1","TICKER2"),
        help="Compare two firms"
    )


    parser.add_argument(
        "--format",
        default="json",
        choices=[
            "json",
            "pretty"
        ]
    )


    args=parser.parse_args()


    if not args.ticker and not args.compare:
        parser.print_help()
        sys.exit(1)


    try:

        # -------------------------
        # Single company
        # -------------------------

        if args.ticker:

            logger.info(
                f"Analyzing {args.ticker}"
            )

            agent=MarketAgent()

            results=agent.analyze_market_risk(
                ticker=args.ticker,
                industry=args.industry
            )

            if results is None:
                sys.exit(1)


            if args.format=="pretty":
                print_analysis_pretty(
                    results
                )

            else:
                print(
                    json.dumps(
                        results,
                        indent=2
                    )
                )


        # -------------------------
        # Comparison mode
        # -------------------------

        elif args.compare:

            t1,t2=args.compare

            logger.info(
                f"Comparing {t1} vs {t2}"
            )

            results=compare_two_companies(
                t1,
                t2,
                args.industry
            )


            if "error" in results:
                sys.exit(1)


            if args.format=="pretty":
                print_comparison_pretty(
                    results
                )

            else:
                print(
                    json.dumps(
                        results,
                        indent=2
                    )
                )


    except KeyboardInterrupt:
        sys.exit(0)

    except Exception as e:
        logger.error(e)
        sys.exit(1)



def print_analysis_pretty(results):

    print("\n"+"="*70)
    print(
      "MARKET SENTINEL - M&A DUE DILIGENCE ANALYSIS"
    )
    print("="*70)

    print(
      f"\nCompany: "
      f"{results['company']} "
      f"({results['ticker']})"
    )

    print(
      f"Current Price: "
      f"${results['current_price']:.2f}"
    )


    # --------- VALUATION SECTION ---------
    print("\n" + "-"*70)
    print("VALUATION ANALYSIS")
    print("-"*70)

    val = results.get('valuation_analysis', {})
    
    if val.get('intrinsic_value'):
        print(
          f"Intrinsic Value: "
          f"${val.get('intrinsic_value', 'N/A'):.2f}"
        )

    print(
      f"P/E Ratio: "
      f"{val.get('pe_ratio', 'N/A')}"
    )

    print(
      f"Industry P/E: "
      f"{val.get('industry_pe_avg', 'N/A')}"
    )

    print(
      f"Valuation Gap: "
      f"{val.get('valuation_gap_percent', 'N/A')}%"
    )

    print(
      f"Volatility (Annual): "
      f"{val.get('volatility_annual', 'N/A')}%"
    )

    print(
      f"Valuation Risk Score: "
      f"{val.get('valuation_risk_score', 'N/A')}/100"
    )


    # --------- EBITDA SECTION ---------
    print("\n" + "-"*70)
    print("EBITDA ANALYSIS")
    print("-"*70)

    ebitda = results.get('ebitda_analysis')
    
    if ebitda:
        print(
          f"EBITDA Margin: "
          f"{ebitda.get('margin_percent', 'N/A')}%"
        )
        print(
          f"Quality: "
          f"{ebitda.get('quality', 'N/A')}"
        )
        print(
          f"vs Industry Benchmark: "
          f"{ebitda.get('vs_industry_benchmark', 'N/A')}%"
        )
        print(
          f"Risk Score: "
          f"{ebitda.get('risk_score', 'N/A')}/100"
        )
    else:
        print("EBITDA data unavailable")


    # --------- CASH FLOW SECTION ---------
    print("\n" + "-"*70)
    print("CASH FLOW ANALYSIS")
    print("-"*70)

    cashflow = results.get('cashflow_analysis')
    
    if cashflow:
        print(
          f"Free Cash Flow: "
          f"${cashflow.get('free_cash_flow', 'N/A'):.2f}M"
        )
        print(
          f"FCF Margin: "
          f"{cashflow.get('fcf_margin_percent', 'N/A')}%"
        )
        print(
          f"Quality: "
          f"{cashflow.get('quality', 'N/A')}"
        )
        print(
          f"Sustainability Score: "
          f"{cashflow.get('sustainability_score', 'N/A')}/100"
        )
        print(
          f"Risk Score: "
          f"{cashflow.get('risk_score', 'N/A')}/100"
        )
    else:
        print("Cash flow data unavailable")


    # --------- SYSTEMATIC RISK SECTION ---------
    print("\n" + "-"*70)
    print("SYSTEMATIC RISK ANALYSIS (CAPM)")
    print("-"*70)

    sys_risk = results.get('systematic_risk_analysis')
    
    if sys_risk:
        print(
          f"Beta: "
          f"{sys_risk.get('beta', 'N/A')}"
        )
        print(
          f"CAPM Expected Return: "
          f"{sys_risk.get('capm_expected_return_percent', 'N/A')}%"
        )
        print(
          f"Risk Category: "
          f"{sys_risk.get('risk_category', 'N/A')}"
        )
        print(
          f"Risk Score: "
          f"{sys_risk.get('risk_score', 'N/A')}/100"
        )
    else:
        print("Systematic risk data unavailable")


    # --------- ACQUISITION METRICS ---------
    print("\n" + "="*70)
    print("ACQUISITION METRICS")
    print("="*70)

    acq = results.get('acquisition_metrics', {})
    
    print(
      f"Composite Risk Score: "
      f"{acq.get('composite_risk_score', 'N/A')}/100"
    )

    print(
      f"Risk Classification: "
      f"{acq.get('risk_classification', 'N/A')}"
    )

    print(
      f"Suggested Valuation Discount: "
      f"{acq.get('suggested_valuation_discount_percent', 'N/A')}%"
    )

    print(
      f"Suggested Acquisition Price: "
      f"${acq.get('suggested_acquisition_price', 'N/A'):.2f}"
    )

    print("\n" + "="*70)



def print_comparison_pretty(results):

    print("\n"+"="*70)
    print("MARKET SENTINEL - COMPANY COMPARISON")
    print("="*70)

    c1=results["company_1"]
    c2=results["company_2"]
    rec=results["recommendation"]


    print(
      f"\n{c1['ticker']} ({c1['name']})"
    )
    print(
      f"  Composite Risk Score: {c1['composite_risk_score']}/100"
    )
    print(
      f"  Risk Classification: {c1['risk_classification']}"
    )

    print(
      f"\n{c2['ticker']} ({c2['name']})"
    )
    print(
      f"  Composite Risk Score: {c2['composite_risk_score']}/100"
    )
    print(
      f"  Risk Classification: {c2['risk_classification']}"
    )


    print("\n" + "-"*70)
    print("RECOMMENDATION")
    print("-"*70)

    print(
      f"Safer Investment: "
      f"{rec['safer_investment']}"
    )

    print(
      f"Risk Margin: "
      f"{rec['risk_margin']}"
    )

    print(
      f"Safer Company Discount: "
      f"{rec['safer_company_discount']}%"
    )

    print(
      f"Riskier Company Discount: "
      f"{rec['riskier_company_discount']}%"
    )

    print(
      f"Reason: "
      f"{rec['reason']}"
    )

    print("\n"+"="*70)



if __name__=="__main__":
    main()