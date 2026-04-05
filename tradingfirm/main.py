"""TradingFirm CLI — Run the multi-agent analysis pipeline.

Usage:
    python -m tradingfirm.main --symbol TATAMOTORS.NS --date 2026-04-04
    python -m tradingfirm.main --symbol TCS.NS --date 2026-04-04 --debug
"""

import argparse
import json
import sys
from datetime import date

from tradingfirm.config import load_config
from tradingfirm.core.graph.trading_graph import TradingAgentsGraph


def main():
    parser = argparse.ArgumentParser(
        description="TradingFirm — AI-Powered Multi-Agent Stock Analysis"
    )
    parser.add_argument(
        "--symbol",
        type=str,
        required=True,
        help="Stock symbol to analyze (e.g., TATAMOTORS.NS, AAPL, TCS.NS)",
    )
    parser.add_argument(
        "--date",
        type=str,
        default=str(date.today()),
        help="Analysis date in YYYY-MM-DD format (default: today)",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode (shows each agent's output)",
    )
    parser.add_argument(
        "--analysts",
        type=str,
        nargs="+",
        default=["market", "social", "news", "fundamentals"],
        help="Which analysts to run (default: all four)",
    )

    args = parser.parse_args()

    # Load config
    config = load_config()

    print(f"\n{'='*60}")
    print(f"  TradingFirm — Multi-Agent Analysis Engine")
    print(f"{'='*60}")
    print(f"  Symbol:    {args.symbol}")
    print(f"  Date:      {args.date}")
    print(f"  Analysts:  {', '.join(args.analysts)}")
    print(f"  LLM:       {config['llm_provider']} ({config['quick_think_llm']} / {config['deep_think_llm']})")
    print(f"  Debug:     {args.debug}")
    print(f"{'='*60}\n")

    # Initialize the graph
    ta = TradingAgentsGraph(
        selected_analysts=args.analysts,
        debug=args.debug,
        config=config,
    )

    # Run the pipeline
    print("Running analysis pipeline...\n")
    final_state, decision = ta.propagate(args.symbol, args.date)

    # Print results
    print(f"\n{'='*60}")
    print(f"  FINAL DECISION")
    print(f"{'='*60}\n")

    print(f"Action: {decision.get('action', 'N/A')}")
    print(f"Rating: {decision.get('rating', 'N/A')}")
    print(f"Entry:  {decision.get('entry', 'N/A')}")
    print(f"SL:     {decision.get('stop_loss', 'N/A')}")
    print(f"T1:     {decision.get('target_1', 'N/A')}")
    print(f"T2:     {decision.get('target_2', 'N/A')}")
    print(f"R:R:    {decision.get('risk_reward', 'N/A')}")
    print(f"Hold:   {decision.get('hold_period', 'N/A')}")
    print(f"Conf:   {decision.get('confidence', 'N/A')}/10")

    print(f"\n{'='*60}")
    print(f"  FULL ANALYSIS")
    print(f"{'='*60}\n")
    print(final_state.get("final_trade_decision", "No decision generated."))

    print(f"\n{'='*60}")
    print(f"  Analysis complete. Logs saved to results/{args.symbol}/logs/")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
