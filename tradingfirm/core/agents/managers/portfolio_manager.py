"""Portfolio Manager agent.

Makes the FINAL trade decision after evaluating the risk debate.
Uses the DEEP thinking LLM (Sonnet) for highest quality reasoning.
Produces the definitive BUY/SELL/HOLD output with full trade parameters.
"""

from tradingfirm.core.agents.utils.agent_utils import build_instrument_context


def create_portfolio_manager(llm, memory):
    """Create a portfolio manager node for LangGraph.

    This is the final decision maker. Uses deep-thinking LLM.
    """

    def portfolio_manager_node(state) -> dict:
        instrument_context = build_instrument_context(state["company_of_interest"])
        history = state["risk_debate_state"]["history"]
        risk_debate_state = state["risk_debate_state"]
        market_research_report = state["market_report"]
        news_report = state["news_report"]
        fundamentals_report = state["fundamentals_report"]
        sentiment_report = state["sentiment_report"]
        trader_plan = state["trader_investment_plan"]

        curr_situation = (
            f"{market_research_report}\n\n{sentiment_report}\n\n"
            f"{news_report}\n\n{fundamentals_report}"
        )
        past_memories = memory.get_memories(curr_situation, n_matches=2)

        past_memory_str = ""
        for rec in past_memories:
            past_memory_str += rec["recommendation"] + "\n\n"

        prompt = f"""As the Portfolio Manager, synthesize the risk analysts' debate and deliver the final trading decision
for {state["company_of_interest"]}.

{instrument_context}

Trader's Proposed Plan:
{trader_plan}

Risk Debate History:
{history}

Your past reflections on similar decisions:
{past_memory_str if past_memory_str else "No past memories."}

Deliver your FINAL decision in this format:

RATING: One of [Buy, Overweight, Hold, Underweight, Sell]

EXECUTIVE SUMMARY:
A concise 3-4 sentence summary explaining your decision and what drove it.

INVESTMENT THESIS:
The core reason for your rating, anchored in the strongest evidence from the debate.

FINAL TRADE PARAMETERS:
- Action: BUY / SELL / SKIP
- Entry Price: specific price
- Stop Loss: specific price
- Target 1: first profit target
- Target 2: stretch target
- Shares/Position Size: based on 1% capital risk per trade
- Risk/Reward Ratio: calculated
- Hold Period: expected days
- Confidence: 1-10

KEY RISKS TO MONITOR:
List the top 3 things that would invalidate this trade and require immediate exit.

Be decisive. This is the final word — no more debate after this."""

        response = llm.invoke(prompt)

        new_risk_debate_state = {
            "judge_decision": response.content,
            "history": risk_debate_state.get("history", ""),
            "aggressive_history": risk_debate_state.get("aggressive_history", ""),
            "conservative_history": risk_debate_state.get("conservative_history", ""),
            "neutral_history": risk_debate_state.get("neutral_history", ""),
            "latest_speaker": "Judge",
            "current_aggressive_response": risk_debate_state.get(
                "current_aggressive_response", ""
            ),
            "current_conservative_response": risk_debate_state.get(
                "current_conservative_response", ""
            ),
            "current_neutral_response": risk_debate_state.get(
                "current_neutral_response", ""
            ),
            "count": risk_debate_state.get("count", 0),
        }

        return {
            "risk_debate_state": new_risk_debate_state,
            "final_trade_decision": response.content,
        }

    return portfolio_manager_node
