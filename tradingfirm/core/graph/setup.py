"""Graph construction — builds the full LangGraph state machine.

Defines all nodes, edges, conditional routing, and the complete workflow
topology: analysts → debate → trader → risk debate → portfolio manager.
"""

from typing import Dict

from langchain_core.messages import RemoveMessage
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from tradingfirm.core.agents.analysts import (
    create_fundamentals_analyst,
    create_market_analyst,
    create_news_analyst,
    create_social_media_analyst,
)
from tradingfirm.core.agents.managers import (
    create_portfolio_manager,
    create_research_manager,
)
from tradingfirm.core.agents.researchers import (
    create_bear_researcher,
    create_bull_researcher,
    create_market_historian,
)
from tradingfirm.core.agents.risk_mgmt import (
    create_aggressive_debator,
    create_conservative_debator,
    create_neutral_debator,
)
from tradingfirm.core.agents.trader import create_trader
from tradingfirm.core.agents.utils.agent_states import AgentState
from tradingfirm.core.graph.conditional_logic import ConditionalLogic


def create_msg_delete():
    """Create a node that clears messages between analyst stages.

    This prevents tool call messages from one analyst polluting the next.
    """

    def delete_messages(state) -> dict:
        messages = state.get("messages", [])
        return {"messages": [RemoveMessage(id=m.id) for m in messages]}

    return delete_messages


class GraphSetup:
    """Handles the setup and compilation of the agent workflow graph."""

    def __init__(
        self,
        quick_thinking_llm,
        deep_thinking_llm,
        tool_nodes: Dict[str, ToolNode],
        bull_memory,
        bear_memory,
        trader_memory,
        invest_judge_memory,
        portfolio_manager_memory,
        conditional_logic: ConditionalLogic,
        graph_client=None,
    ):
        self.quick_thinking_llm = quick_thinking_llm
        self.deep_thinking_llm = deep_thinking_llm
        self.tool_nodes = tool_nodes
        self.bull_memory = bull_memory
        self.bear_memory = bear_memory
        self.trader_memory = trader_memory
        self.invest_judge_memory = invest_judge_memory
        self.portfolio_manager_memory = portfolio_manager_memory
        self.conditional_logic = conditional_logic
        self.graph_client = graph_client  # None = Historian uses graceful degradation

    def setup_graph(
        self, selected_analysts=None
    ):
        """Set up and compile the agent workflow graph.

        Args:
            selected_analysts: List of analyst types to include.
                Options: "market", "social", "news", "fundamentals"
        """
        if selected_analysts is None:
            selected_analysts = ["market", "social", "news", "fundamentals"]

        if not selected_analysts:
            raise ValueError("At least one analyst must be selected.")

        # ── Create analyst nodes ──────────────────────────────────────

        analyst_nodes = {}
        delete_nodes = {}
        tool_nodes = {}

        if "market" in selected_analysts:
            analyst_nodes["market"] = create_market_analyst(self.quick_thinking_llm)
            delete_nodes["market"] = create_msg_delete()
            tool_nodes["market"] = self.tool_nodes["market"]

        if "social" in selected_analysts:
            analyst_nodes["social"] = create_social_media_analyst(
                self.quick_thinking_llm
            )
            delete_nodes["social"] = create_msg_delete()
            tool_nodes["social"] = self.tool_nodes["social"]

        if "news" in selected_analysts:
            analyst_nodes["news"] = create_news_analyst(self.quick_thinking_llm)
            delete_nodes["news"] = create_msg_delete()
            tool_nodes["news"] = self.tool_nodes["news"]

        if "fundamentals" in selected_analysts:
            analyst_nodes["fundamentals"] = create_fundamentals_analyst(
                self.quick_thinking_llm
            )
            delete_nodes["fundamentals"] = create_msg_delete()
            tool_nodes["fundamentals"] = self.tool_nodes["fundamentals"]

        # ── Create researcher and manager nodes ───────────────────────

        bull_researcher_node = create_bull_researcher(
            self.quick_thinking_llm, self.bull_memory
        )
        bear_researcher_node = create_bear_researcher(
            self.quick_thinking_llm, self.bear_memory
        )
        historian_node = create_market_historian(
            self.quick_thinking_llm, self.graph_client
        )
        research_manager_node = create_research_manager(
            self.deep_thinking_llm, self.invest_judge_memory
        )
        trader_node = create_trader(self.quick_thinking_llm, self.trader_memory)

        # ── Create risk analysis nodes ────────────────────────────────

        aggressive_analyst = create_aggressive_debator(self.quick_thinking_llm)
        conservative_analyst = create_conservative_debator(self.quick_thinking_llm)
        neutral_analyst = create_neutral_debator(self.quick_thinking_llm)
        portfolio_manager_node = create_portfolio_manager(
            self.deep_thinking_llm, self.portfolio_manager_memory
        )

        # ── Build the graph ───────────────────────────────────────────

        workflow = StateGraph(AgentState)

        # Add analyst nodes (sequential: one after another)
        for analyst_type, node in analyst_nodes.items():
            workflow.add_node(f"{analyst_type.capitalize()} Analyst", node)
            workflow.add_node(
                f"Msg Clear {analyst_type.capitalize()}", delete_nodes[analyst_type]
            )
            workflow.add_node(f"tools_{analyst_type}", tool_nodes[analyst_type])

        # Add debate and decision nodes
        workflow.add_node("Bull Researcher", bull_researcher_node)
        workflow.add_node("Bear Researcher", bear_researcher_node)
        workflow.add_node("Market Historian", historian_node)
        workflow.add_node("Research Manager", research_manager_node)
        workflow.add_node("Trader", trader_node)
        workflow.add_node("Aggressive Analyst", aggressive_analyst)
        workflow.add_node("Conservative Analyst", conservative_analyst)
        workflow.add_node("Neutral Analyst", neutral_analyst)
        workflow.add_node("Portfolio Manager", portfolio_manager_node)

        # ── Define edges ──────────────────────────────────────────────

        # START → first analyst
        first_analyst = selected_analysts[0]
        workflow.add_edge(START, f"{first_analyst.capitalize()} Analyst")

        # Connect analysts in sequence with tool loops
        for i, analyst_type in enumerate(selected_analysts):
            current_analyst = f"{analyst_type.capitalize()} Analyst"
            current_tools = f"tools_{analyst_type}"
            current_clear = f"Msg Clear {analyst_type.capitalize()}"

            # Analyst → (tools or message clear)
            workflow.add_conditional_edges(
                current_analyst,
                getattr(self.conditional_logic, f"should_continue_{analyst_type}"),
                [current_tools, current_clear],
            )
            # Tools → back to analyst (for multi-turn tool use)
            workflow.add_edge(current_tools, current_analyst)

            # Message clear → next analyst (or Bull Researcher if last)
            if i < len(selected_analysts) - 1:
                next_analyst = f"{selected_analysts[i + 1].capitalize()} Analyst"
                workflow.add_edge(current_clear, next_analyst)
            else:
                workflow.add_edge(current_clear, "Bull Researcher")

        # ── Investment debate edges (Bull → Bear → Historian → repeat) ─

        workflow.add_conditional_edges(
            "Bull Researcher",
            self.conditional_logic.should_continue_debate,
            {
                "Bear Researcher": "Bear Researcher",
                "Research Manager": "Research Manager",
            },
        )
        workflow.add_conditional_edges(
            "Bear Researcher",
            self.conditional_logic.should_continue_debate,
            {
                "Market Historian": "Market Historian",
                "Research Manager": "Research Manager",
            },
        )
        workflow.add_conditional_edges(
            "Market Historian",
            self.conditional_logic.should_continue_debate,
            {
                "Bull Researcher": "Bull Researcher",
                "Research Manager": "Research Manager",
            },
        )
        workflow.add_edge("Research Manager", "Trader")

        # ── Trader → Risk debate edges ────────────────────────────────

        workflow.add_edge("Trader", "Aggressive Analyst")

        workflow.add_conditional_edges(
            "Aggressive Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Conservative Analyst": "Conservative Analyst",
                "Portfolio Manager": "Portfolio Manager",
            },
        )
        workflow.add_conditional_edges(
            "Conservative Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Neutral Analyst": "Neutral Analyst",
                "Portfolio Manager": "Portfolio Manager",
            },
        )
        workflow.add_conditional_edges(
            "Neutral Analyst",
            self.conditional_logic.should_continue_risk_analysis,
            {
                "Aggressive Analyst": "Aggressive Analyst",
                "Portfolio Manager": "Portfolio Manager",
            },
        )

        # ── Portfolio Manager → END ───────────────────────────────────

        workflow.add_edge("Portfolio Manager", END)

        return workflow.compile()
