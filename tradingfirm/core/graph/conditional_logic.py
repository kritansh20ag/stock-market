"""Conditional logic for LangGraph edges.

Controls tool routing, debate round limits, and risk debate rotation.
"""


class ConditionalLogic:
    """Routing functions used as conditional edges in the LangGraph state machine."""

    def __init__(self, max_debate_rounds: int = 1, max_risk_discuss_rounds: int = 1):
        self.max_debate_rounds = max_debate_rounds
        self.max_risk_discuss_rounds = max_risk_discuss_rounds

    # ── Analyst tool routing ──────────────────────────────────────────

    def should_continue_market(self, state) -> str:
        """Route: Technical Analyst → tools or message clear."""
        return self._should_continue_analyst(state, "market")

    def should_continue_social(self, state) -> str:
        """Route: Sentiment Analyst → tools or message clear."""
        return self._should_continue_analyst(state, "social")

    def should_continue_news(self, state) -> str:
        """Route: News Analyst → tools or message clear."""
        return self._should_continue_analyst(state, "news")

    def should_continue_fundamentals(self, state) -> str:
        """Route: Fundamental Analyst → tools or message clear."""
        return self._should_continue_analyst(state, "fundamentals")

    def _should_continue_analyst(self, state, analyst_type: str) -> str:
        """Check if an analyst's last message has tool calls."""
        last_msg = state["messages"][-1]
        if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
            return f"tools_{analyst_type}"
        return f"Msg Clear {analyst_type.capitalize()}"

    # ── Investment debate routing ─────────────────────────────────────

    def should_continue_debate(self, state) -> str:
        """Control bull/bear/historian debate rounds.

        Debate flow: Bull → Bear → Historian → (repeat) → Research Manager
        Each 'round' = bull + bear + historian = count increases by 3.
        """
        count = state["investment_debate_state"]["count"]
        max_turns = self.max_debate_rounds * 3  # Each round = bull + bear + historian

        if count >= max_turns:
            return "Research Manager"

        turn_in_round = count % 3
        if turn_in_round == 0:
            return "Bull Researcher"
        elif turn_in_round == 1:
            return "Bear Researcher"
        else:
            return "Market Historian"

    # ── Risk debate routing ───────────────────────────────────────────

    def should_continue_risk_analysis(self, state) -> str:
        """Control risk debate rotation.

        Flow: Aggressive → Conservative → Neutral → (repeat) → Portfolio Manager
        Each 'round' = all 3 speak = count increases by 3.
        """
        count = state["risk_debate_state"]["count"]
        max_turns = self.max_risk_discuss_rounds * 3  # Each round = 3 speakers

        if count >= max_turns:
            return "Portfolio Manager"

        # Rotate: 0=conservative, 1=neutral, 2=aggressive, ...
        speakers = ["Conservative Analyst", "Neutral Analyst", "Aggressive Analyst"]
        return speakers[count % 3]
