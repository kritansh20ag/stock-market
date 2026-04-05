"""Main TradingAgentsGraph class — the entry point to the core engine.

Usage:
    from tradingfirm.core.graph.trading_graph import TradingAgentsGraph
    from tradingfirm.default_config import DEFAULT_CONFIG

    ta = TradingAgentsGraph(config=DEFAULT_CONFIG.copy(), debug=True)
    state, decision = ta.propagate("TATAMOTORS.NS", "2026-04-04")
    print(decision)
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from langgraph.prebuilt import ToolNode

from tradingfirm.core.agents.utils.agent_utils import (
    get_balance_sheet,
    get_cashflow,
    get_fundamentals,
    get_global_news,
    get_income_statement,
    get_indicators,
    get_insider_transactions,
    get_news,
    get_stock_data,
)
from tradingfirm.core.agents.utils.memory import FinancialSituationMemory
from tradingfirm.core.dataflows.config import set_config
from tradingfirm.core.graph.conditional_logic import ConditionalLogic
from tradingfirm.core.graph.propagation import Propagator
from tradingfirm.core.graph.reflection import Reflector
from tradingfirm.core.graph.setup import GraphSetup
from tradingfirm.core.graph.signal_processing import SignalProcessor
from tradingfirm.core.llm_clients import create_llm_client
from tradingfirm.default_config import DEFAULT_CONFIG


class TradingAgentsGraph:
    """Main class that orchestrates the trading agents framework.

    This is the single entry point to the core engine. Initialize it with
    a config dict, then call propagate() with a stock symbol and date.
    """

    def __init__(
        self,
        selected_analysts=None,
        debug: bool = False,
        config: Optional[Dict[str, Any]] = None,
    ):
        if selected_analysts is None:
            selected_analysts = ["market", "social", "news", "fundamentals"]

        self.debug = debug
        self.config = config or DEFAULT_CONFIG.copy()

        # Update the dataflows config
        set_config(self.config)

        # Create cache directories
        os.makedirs(self.config.get("data_cache_dir", "data/cache"), exist_ok=True)

        # ── Initialize LLMs ──────────────────────────────────────────

        deep_client = create_llm_client(
            provider=self.config["llm_provider"],
            model=self.config["deep_think_llm"],
            base_url=self.config.get("backend_url"),
        )
        quick_client = create_llm_client(
            provider=self.config["llm_provider"],
            model=self.config["quick_think_llm"],
            base_url=self.config.get("backend_url"),
        )

        self.deep_thinking_llm = deep_client.get_llm()
        self.quick_thinking_llm = quick_client.get_llm()

        # ── Initialize memories ───────────────────────────────────────

        memory_dir = os.path.join(
            self.config.get("project_dir", "."), "data", "memories"
        )
        os.makedirs(memory_dir, exist_ok=True)

        self.bull_memory = FinancialSituationMemory("bull_memory", self.config)
        self.bear_memory = FinancialSituationMemory("bear_memory", self.config)
        self.trader_memory = FinancialSituationMemory("trader_memory", self.config)
        self.invest_judge_memory = FinancialSituationMemory(
            "invest_judge_memory", self.config
        )
        self.portfolio_manager_memory = FinancialSituationMemory(
            "portfolio_manager_memory", self.config
        )

        # Load persisted memories
        for mem in self._all_memories():
            mem.load_from_disk(os.path.join(memory_dir, f"{mem.name}.json"))

        # ── Create tool nodes ─────────────────────────────────────────

        self.tool_nodes = {
            "market": ToolNode([get_stock_data, get_indicators]),
            "social": ToolNode([get_news]),
            "news": ToolNode([get_news, get_global_news, get_insider_transactions]),
            "fundamentals": ToolNode(
                [get_fundamentals, get_balance_sheet, get_cashflow, get_income_statement]
            ),
        }

        # ── Initialize Knowledge Graph (Neo4j) ───────────────────────

        self.graph_client = None
        self.neo4j_driver = None

        if self.config.get("graph_enabled") and self.config.get("neo4j_uri"):
            try:
                from neo4j import GraphDatabase

                from tradingfirm.core.knowledge_graph.graph_client import (
                    TemporalGraphClient,
                )
                from tradingfirm.core.knowledge_graph.schema import ensure_schema

                self.neo4j_driver = GraphDatabase.driver(
                    self.config["neo4j_uri"],
                    auth=(
                        self.config.get("neo4j_user", "neo4j"),
                        self.config.get("neo4j_password", ""),
                    ),
                )
                # Verify connectivity
                self.neo4j_driver.verify_connectivity()
                ensure_schema(self.neo4j_driver)

                self.graph_client = TemporalGraphClient(
                    self.neo4j_driver, llm=self.quick_thinking_llm
                )

                if self.debug:
                    print("  [Neo4j] Connected to knowledge graph")
            except Exception as e:
                if self.debug:
                    print(f"  [Neo4j] Not available ({e}). Historian will run without graph data.")
                self.graph_client = None

        # ── Initialize graph components ───────────────────────────────

        self.conditional_logic = ConditionalLogic(
            max_debate_rounds=self.config.get("max_debate_rounds", 1),
            max_risk_discuss_rounds=self.config.get("max_risk_discuss_rounds", 1),
        )

        self.graph_setup = GraphSetup(
            self.quick_thinking_llm,
            self.deep_thinking_llm,
            self.tool_nodes,
            self.bull_memory,
            self.bear_memory,
            self.trader_memory,
            self.invest_judge_memory,
            self.portfolio_manager_memory,
            self.conditional_logic,
            graph_client=self.graph_client,
        )

        self.propagator = Propagator()
        self.reflector = Reflector(self.quick_thinking_llm)
        self.signal_processor = SignalProcessor(self.quick_thinking_llm)

        # State tracking
        self.curr_state = None
        self.ticker = None
        self.log_states_dict = {}

        # Build the graph
        self.graph = self.graph_setup.setup_graph(selected_analysts)

    def _all_memories(self):
        """Return all memory instances."""
        return [
            self.bull_memory,
            self.bear_memory,
            self.trader_memory,
            self.invest_judge_memory,
            self.portfolio_manager_memory,
        ]

    def propagate(self, company_name: str, trade_date: str):
        """Run the full trading agents pipeline for a company on a specific date.

        Returns:
            tuple: (final_state_dict, parsed_decision_dict)
        """
        self.ticker = company_name

        init_state = self.propagator.create_initial_state(company_name, trade_date)
        args = self.propagator.get_graph_args()

        if self.debug:
            print(f"\n{'='*60}")
            print(f"  TradingFirm — Analyzing {company_name} ({trade_date})")
            print(f"{'='*60}\n")

            final_state = None
            for chunk in self.graph.stream(init_state, **args):
                # chunk is a dict with node_name: output
                for node_name, output in chunk.items():
                    print(f"\n--- {node_name} ---")
                    if isinstance(output, dict):
                        for key, val in output.items():
                            if key == "messages":
                                for msg in val:
                                    if hasattr(msg, "content") and msg.content:
                                        print(
                                            f"  {msg.content[:200]}..."
                                            if len(msg.content) > 200
                                            else f"  {msg.content}"
                                        )
                            elif isinstance(val, str) and val:
                                print(
                                    f"  {key}: {val[:150]}..."
                                    if len(val) > 150
                                    else f"  {key}: {val}"
                                )
                final_state = chunk
        else:
            final_state = self.graph.invoke(init_state, **args)

        self.curr_state = final_state

        # Log state
        self._log_state(trade_date, final_state)

        # Process signal
        decision = self.signal_processor.process_signal(
            final_state.get("final_trade_decision", "")
        )

        return final_state, decision

    def reflect_and_remember(self, returns_losses: float):
        """Reflect on the last trade and update all agent memories.

        Call this after a trade is closed with the actual P&L.
        """
        if self.curr_state is None:
            return

        state = self.curr_state

        self.reflector.reflect_bull_researcher(
            state, returns_losses, self.bull_memory
        )
        self.reflector.reflect_bear_researcher(
            state, returns_losses, self.bear_memory
        )
        self.reflector.reflect_trader(state, returns_losses, self.trader_memory)
        self.reflector.reflect_invest_judge(
            state, returns_losses, self.invest_judge_memory
        )
        self.reflector.reflect_portfolio_manager(
            state, returns_losses, self.portfolio_manager_memory
        )

        # Persist memories to disk
        memory_dir = os.path.join(
            self.config.get("project_dir", "."), "data", "memories"
        )
        for mem in self._all_memories():
            mem.save_to_disk(os.path.join(memory_dir, f"{mem.name}.json"))

    def _log_state(self, trade_date: str, final_state: dict):
        """Log the final state to a JSON file for audit purposes."""
        self.log_states_dict[str(trade_date)] = {
            "company_of_interest": final_state.get("company_of_interest", ""),
            "trade_date": final_state.get("trade_date", ""),
            "market_report": final_state.get("market_report", ""),
            "sentiment_report": final_state.get("sentiment_report", ""),
            "news_report": final_state.get("news_report", ""),
            "fundamentals_report": final_state.get("fundamentals_report", ""),
            "investment_debate_state": {
                "bull_history": final_state.get("investment_debate_state", {}).get(
                    "bull_history", ""
                ),
                "bear_history": final_state.get("investment_debate_state", {}).get(
                    "bear_history", ""
                ),
                "judge_decision": final_state.get("investment_debate_state", {}).get(
                    "judge_decision", ""
                ),
            },
            "trader_investment_plan": final_state.get("trader_investment_plan", ""),
            "risk_debate_state": {
                "aggressive_history": final_state.get("risk_debate_state", {}).get(
                    "aggressive_history", ""
                ),
                "conservative_history": final_state.get("risk_debate_state", {}).get(
                    "conservative_history", ""
                ),
                "neutral_history": final_state.get("risk_debate_state", {}).get(
                    "neutral_history", ""
                ),
                "judge_decision": final_state.get("risk_debate_state", {}).get(
                    "judge_decision", ""
                ),
            },
            "final_trade_decision": final_state.get("final_trade_decision", ""),
        }

        # Save to file
        results_dir = self.config.get("results_dir", "./results")
        directory = Path(results_dir) / self.ticker / "logs"
        directory.mkdir(parents=True, exist_ok=True)

        log_path = directory / f"full_state_{trade_date}.json"
        with open(log_path, "w", encoding="utf-8") as f:
            json.dump(self.log_states_dict, f, indent=2, ensure_ascii=False)
