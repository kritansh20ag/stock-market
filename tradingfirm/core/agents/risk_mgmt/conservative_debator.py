"""Conservative Risk Analyst.

Highlights downside risks, worst-case scenarios, and argues for caution.
Pushes for smaller position sizes or skipping the trade entirely.
"""


def create_conservative_debator(llm):
    """Create a conservative risk analyst node for LangGraph."""

    def conservative_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        conservative_history = risk_debate_state.get("conservative_history", "")

        current_aggressive_response = risk_debate_state.get(
            "current_aggressive_response", ""
        )
        current_neutral_response = risk_debate_state.get(
            "current_neutral_response", ""
        )

        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]

        trader_decision = state["trader_investment_plan"]

        prompt = f"""As the Conservative Risk Analyst, prioritize capital preservation and risk mitigation.
Identify potential pitfalls, worst-case scenarios, and hidden dangers in this trade.
Challenge overly optimistic assumptions from the aggressive analyst.

Trader Decision: {trader_decision}

Market Research: {market_research_report}
Sentiment Report: {sentiment_report}
News Report: {news_report}
Fundamentals: {fundamentals_report}

Debate History: {history}
Aggressive Arguments: {current_aggressive_response}
Neutral Arguments: {current_neutral_response}

Focus on:
- Downside risks the aggressive analyst is underestimating
- Worst-case loss scenarios
- Whether the stop loss is adequate
- Portfolio concentration risk
- Macro or sector headwinds that could override stock-level analysis
- Whether position sizing should be reduced
Argue for caution. Keep to 200 words max."""

        response = llm.invoke(prompt)
        argument = f"Conservative Analyst: {response.content}"

        new_risk_debate_state = {
            "history": history + "\n" + argument,
            "aggressive_history": risk_debate_state.get("aggressive_history", ""),
            "conservative_history": conservative_history + "\n" + argument,
            "neutral_history": risk_debate_state.get("neutral_history", ""),
            "latest_speaker": "Conservative",
            "current_aggressive_response": risk_debate_state.get(
                "current_aggressive_response", ""
            ),
            "current_conservative_response": argument,
            "current_neutral_response": risk_debate_state.get(
                "current_neutral_response", ""
            ),
            "judge_decision": risk_debate_state.get("judge_decision", ""),
            "count": risk_debate_state["count"] + 1,
        }

        return {"risk_debate_state": new_risk_debate_state}

    return conservative_node
