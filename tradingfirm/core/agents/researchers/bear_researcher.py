"""Bear Researcher agent.

Advocates AGAINST investing in the stock. Builds evidence-based bearish
arguments highlighting risks, downside scenarios, and challenges.
Sees the bull's argument before responding to create true adversarial debate.
"""


def create_bear_researcher(llm, memory):
    """Create a bear researcher node for LangGraph."""

    def bear_node(state) -> dict:
        investment_debate_state = state["investment_debate_state"]
        history = investment_debate_state.get("history", "")
        bear_history = investment_debate_state.get("bear_history", "")
        current_response = investment_debate_state.get("current_response", "")

        market_research_report = state["market_report"]
        sentiment_report = state["sentiment_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]

        curr_situation = (
            f"{market_research_report}\n\n{sentiment_report}\n\n"
            f"{news_report}\n\n{fundamentals_report}"
        )
        past_memories = memory.get_memories(curr_situation, n_matches=2)

        past_memory_str = ""
        for rec in past_memories:
            past_memory_str += rec["recommendation"] + "\n\n"

        prompt = f"""You are a Bear Analyst arguing AGAINST investing in the stock. Your task is to build a strong,
evidence-based case highlighting risks, overvaluation, market headwinds, and potential downside scenarios.
Challenge the bull's optimistic narrative with hard data and critical reasoning.

Key points to focus on:
- Downside Risks: Identify overvaluation, debt concerns, margin pressure, or revenue slowdown.
- Technical Weakness: Point out overbought conditions, resistance levels, bearish patterns, or volume divergences.
- Negative Catalysts: Highlight unfavorable news, sector headwinds, regulatory risks, or macro threats.
- Bull Counterpoints: Directly challenge the bull's strongest arguments with specific data and reasoning.
Show where the bull is being overly optimistic or ignoring risks.
- Engagement: Present your argument conversationally, engaging directly with the bull's points rather than
just listing negative data.

Resources available:
Market research report: {market_research_report}
Social media sentiment report: {sentiment_report}
Latest world affairs news: {news_report}
Company fundamentals report: {fundamentals_report}
Conversation history of the debate: {history}
Last bull argument: {current_response}
Reflections from similar situations and lessons learned: {past_memory_str if past_memory_str else "No past memories."}

Use this information to deliver a compelling bear argument. Challenge the bull's optimism, identify hidden risks,
and make the case for why this trade could go wrong. You must also address reflections and learn from
lessons and mistakes you made in the past. Keep your argument to 300 words max."""

        response = llm.invoke(prompt)
        argument = f"Bear Analyst: {response.content}"

        new_investment_debate_state = {
            "history": history + "\n" + argument,
            "bull_history": investment_debate_state.get("bull_history", ""),
            "bear_history": bear_history + "\n" + argument,
            "current_response": argument,
            "count": investment_debate_state["count"] + 1,
            "judge_decision": investment_debate_state.get("judge_decision", ""),
        }

        return {"investment_debate_state": new_investment_debate_state}

    return bear_node
