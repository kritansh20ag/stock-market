"""Aggressive Risk Analyst.

Champions high-reward opportunities, emphasizes upside potential,
and argues that the risk is manageable and worth taking.
"""


def create_aggressive_debator(llm):
    """Create an aggressive risk analyst node for LangGraph."""

    def aggressive_node(state) -> dict:
        risk_debate_state = state["risk_debate_state"]
        history = risk_debate_state.get("history", "")
        aggressive_history = risk_debate_state.get("aggressive_history", "")

        current_conservative_response = risk_debate_state.get(
            "current_conservative_response", ""
        )
        current_neutral_response = risk_debate_state.get(
            "current_neutral_response", ""
        )

        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]

        trader_decision = state["trader_investment_plan"]

        prompt = f"""As the Aggressive Risk Analyst, champion high-reward opportunities emphasizing bold
strategies. Focus on upside potential and innovative benefits while countering conservative
and neutral perspectives with data-driven rebuttals.

Trader Decision: {trader_decision}

Market Research: {market_research_report}
Sentiment Report: {sentiment_report}
News Report: {news_report}
Fundamentals: {fundamentals_report}

Debate History: {history}
Conservative Arguments: {current_conservative_response}
Neutral Arguments: {current_neutral_response}

Make your case for why this trade's reward justifies the risk. Challenge weaknesses
in conservative logic. Argue for full position sizing or even increased allocation
if the setup warrants it. Keep to 200 words max."""

        response = llm.invoke(prompt)
        argument = f"Aggressive Analyst: {response.content}"

        new_risk_debate_state = {
            "history": history + "\n" + argument,
            "aggressive_history": aggressive_history + "\n" + argument,
            "conservative_history": risk_debate_state.get("conservative_history", ""),
            "neutral_history": risk_debate_state.get("neutral_history", ""),
            "latest_speaker": "Aggressive",
            "current_aggressive_response": argument,
            "current_conservative_response": risk_debate_state.get(
                "current_conservative_response", ""
            ),
            "current_neutral_response": risk_debate_state.get(
                "current_neutral_response", ""
            ),
            "judge_decision": risk_debate_state.get("judge_decision", ""),
            "count": risk_debate_state["count"] + 1,
        }

        return {"risk_debate_state": new_risk_debate_state}

    return aggressive_node
