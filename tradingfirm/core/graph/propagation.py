"""State initialization for the LangGraph pipeline.

Creates the initial AgentState with empty fields before propagation begins.
"""


class Propagator:
    """Handles initial state creation and graph execution arguments."""

    def create_initial_state(self, company_name: str, trade_date: str) -> dict:
        """Create the initial AgentState dict for graph invocation."""
        return {
            "messages": [],
            "company_of_interest": company_name,
            "trade_date": trade_date,
            "sender": "",
            "market_report": "",
            "sentiment_report": "",
            "news_report": "",
            "fundamentals_report": "",
            "investment_debate_state": {
                "bull_history": "",
                "bear_history": "",
                "historian_history": "",
                "history": "",
                "current_response": "",
                "judge_decision": "",
                "count": 0,
            },
            "risk_debate_state": {
                "aggressive_history": "",
                "conservative_history": "",
                "neutral_history": "",
                "history": "",
                "latest_speaker": "",
                "current_aggressive_response": "",
                "current_conservative_response": "",
                "current_neutral_response": "",
                "judge_decision": "",
                "count": 0,
            },
            "investment_plan": "",
            "trader_investment_plan": "",
            "final_trade_decision": "",
        }

    def get_graph_args(self) -> dict:
        """Get arguments for graph.stream() or graph.invoke()."""
        return {"config": {"recursion_limit": 100}}
