"""Neutral Risk Analyst.

Provides a balanced perspective, weighing both upside and downside.
Focuses on risk-adjusted returns and suggests practical adjustments.
"""


def create_neutral_debator(llm):
    """Create a neutral risk analyst node for LangGraph."""

    def neutral_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        neutral_history = risk_debate_state.get("neutral_history", "")

        current_aggressive_response = risk_debate_state.get(
            "current_aggressive_response", ""
        )
        current_conservative_response = risk_debate_state.get(
            "current_conservative_response", ""
        )

        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]

        trader_decision = state["trader_investment_plan"]

        prompt = f"""As the Neutral Risk Analyst, provide a balanced and pragmatic assessment.
Weigh both the aggressive and conservative viewpoints objectively.
Focus on risk-adjusted returns and practical position management.

Trader Decision: {trader_decision}

Market Research: {market_research_report}
Sentiment Report: {sentiment_report}
News Report: {news_report}
Fundamentals: {fundamentals_report}

Debate History: {history}
Aggressive Arguments: {current_aggressive_response}
Conservative Arguments: {current_conservative_response}

Focus on:
- Where the aggressive analyst has valid points
- Where the conservative analyst has valid points
- The risk/reward ratio of this specific trade
- Whether position sizing is appropriate
- Practical suggestions for risk management (partial exits, trailing stops)
- Whether the trade makes sense given current market conditions
Provide a balanced recommendation. Keep to 200 words max."""

        response = llm.invoke(prompt)
        argument = f"Neutral Analyst: {response.content}"

        new_risk_debate_state = {
            "history": history + "\n" + argument,
            "aggressive_history": risk_debate_state.get("aggressive_history", ""),
            "conservative_history": risk_debate_state.get("conservative_history", ""),
            "neutral_history": neutral_history + "\n" + argument,
            "latest_speaker": "Neutral",
            "current_aggressive_response": risk_debate_state.get(
                "current_aggressive_response", ""
            ),
            "current_conservative_response": risk_debate_state.get(
                "current_conservative_response", ""
            ),
            "current_neutral_response": argument,
            "judge_decision": risk_debate_state.get("judge_decision", ""),
            "count": risk_debate_state["count"] + 1,
        }

        return {"risk_debate_state": new_risk_debate_state}

    return neutral_node
