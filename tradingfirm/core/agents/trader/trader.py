"""Trader agent.

Takes the research manager's investment plan and converts it into a
concrete, actionable trade proposal with specific entry/SL/target levels.
"""

import functools

from tradingfirm.core.agents.utils.agent_utils import build_instrument_context


def create_trader(llm, memory):
    """Create a trader node for LangGraph."""

    def trader_node(state, name):
        company_name = state["company_of_interest"]
        instrument_context = build_instrument_context(company_name)
        investment_plan = state["investment_plan"]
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
        if past_memories:
            for rec in past_memories:
                past_memory_str += rec["recommendation"] + "\n\n"
        else:
            past_memory_str = "No past memories found."

        context = {
            "role": "user",
            "content": (
                f"Based on a comprehensive analysis by a team of analysts, here is an investment "
                f"plan tailored for {company_name}. {instrument_context} This plan incorporates "
                f"insights from current technical market trends, macroeconomic indicators, and "
                f"social media sentiment. Use this plan as a foundation for evaluating your next "
                f"trading decision.\n\nProposed Investment Plan: {investment_plan}\n\n"
                f"Leverage these insights to make an informed and strategic decision."
            ),
        }

        messages = [
            {
                "role": "system",
                "content": (
                    f"You are a trading agent analyzing market data to make investment decisions. "
                    f"Based on your analysis, provide a specific recommendation to buy, sell, or hold. "
                    f"Your trade proposal must include:\n"
                    f"1. ACTION: BUY / SELL / HOLD\n"
                    f"2. ENTRY: Specific price or price range\n"
                    f"3. STOP LOSS: Specific price\n"
                    f"4. TARGET 1: First profit target\n"
                    f"5. TARGET 2: Stretch target\n"
                    f"6. POSITION SIZE: Suggested % of capital\n"
                    f"7. RISK/REWARD RATIO\n"
                    f"8. HOLD PERIOD: Expected duration in trading days\n\n"
                    f"End with a firm decision and always conclude your response with "
                    f"'FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL**' to confirm your recommendation. "
                    f"Apply lessons from past decisions to strengthen your analysis. "
                    f"Here are reflections from similar situations you traded in and the lessons "
                    f"learned: {past_memory_str}"
                ),
            },
            context,
        ]

        result = llm.invoke(messages)

        return {
            "messages": [result],
            "trader_investment_plan": result.content,
            "sender": name,
        }

    return functools.partial(trader_node, name="Trader")
