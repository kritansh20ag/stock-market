"""Post-trade reflection and memory updates.

After a trade is closed, each decision-making agent reflects on the outcome
and stores lessons learned in its BM25 memory for future reference.
"""


class Reflector:
    """Handles post-trade reflection for all agents."""

    def __init__(self, llm):
        self.llm = llm
        self.reflection_prompt = (
            "You are reviewing a past trading decision. Analyze whether the decision was "
            "correct based on the actual outcome. Provide:\n"
            "1. REASONING: Was the decision correct? What market signals were read correctly or missed?\n"
            "2. IMPROVEMENT: What should be done differently next time?\n"
            "3. LESSON: A concise, actionable takeaway for similar future situations.\n"
            "Keep your reflection to 100 words max."
        )

    def reflect_bull_researcher(self, state, returns_losses, memory):
        """Reflect on the bull researcher's argument quality."""
        situation = self._build_situation(state)
        agent_output = state["investment_debate_state"].get("bull_history", "")
        reflection = self._reflect(state, returns_losses, "Bull Researcher", agent_output)
        memory.add_situations([(situation, reflection)])

    def reflect_bear_researcher(self, state, returns_losses, memory):
        """Reflect on the bear researcher's argument quality."""
        situation = self._build_situation(state)
        agent_output = state["investment_debate_state"].get("bear_history", "")
        reflection = self._reflect(state, returns_losses, "Bear Researcher", agent_output)
        memory.add_situations([(situation, reflection)])

    def reflect_trader(self, state, returns_losses, memory):
        """Reflect on the trader's proposal quality."""
        situation = self._build_situation(state)
        agent_output = state.get("trader_investment_plan", "")
        reflection = self._reflect(state, returns_losses, "Trader", agent_output)
        memory.add_situations([(situation, reflection)])

    def reflect_invest_judge(self, state, returns_losses, memory):
        """Reflect on the research manager's verdict quality."""
        situation = self._build_situation(state)
        agent_output = state["investment_debate_state"].get("judge_decision", "")
        reflection = self._reflect(state, returns_losses, "Research Manager", agent_output)
        memory.add_situations([(situation, reflection)])

    def reflect_portfolio_manager(self, state, returns_losses, memory):
        """Reflect on the portfolio manager's final decision quality."""
        situation = self._build_situation(state)
        agent_output = state.get("final_trade_decision", "")
        reflection = self._reflect(state, returns_losses, "Portfolio Manager", agent_output)
        memory.add_situations([(situation, reflection)])

    def _build_situation(self, state) -> str:
        """Build a situation description from all analyst reports."""
        return (
            f"{state.get('market_report', '')}\n\n"
            f"{state.get('sentiment_report', '')}\n\n"
            f"{state.get('news_report', '')}\n\n"
            f"{state.get('fundamentals_report', '')}"
        )

    def _reflect(self, state, returns_losses, agent_name: str, agent_output: str) -> str:
        """Generate a reflection for a specific agent."""
        outcome = "profitable" if returns_losses > 0 else "loss-making"
        company = state.get("company_of_interest", "unknown")

        prompt = (
            f"{self.reflection_prompt}\n\n"
            f"Stock: {company}\n"
            f"Outcome: {outcome} (P&L: {returns_losses})\n"
            f"Your role: {agent_name}\n"
            f"Your analysis at the time:\n{agent_output[:1000]}\n\n"
            f"What did you get right? What did you miss? What's the lesson?"
        )

        response = self.llm.invoke(prompt)
        return response.content
