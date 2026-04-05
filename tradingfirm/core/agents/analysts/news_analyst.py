"""News Analyst agent.

Evaluates recent news, macro events, insider activity, and their
potential impact on the stock. Uses quick-thinking LLM with tool access.
"""

from tradingfirm.core.agents.utils.agent_utils import (
    get_global_news,
    get_insider_transactions,
    get_news,
)


def create_news_analyst(llm):
    """Create a news analyst node for LangGraph."""
    tools = [get_news, get_global_news, get_insider_transactions]
    llm_with_tools = llm.bind_tools(tools)

    def news_analyst_node(state) -> dict:
        company = state["company_of_interest"]
        trade_date = state["trade_date"]

        system_prompt = f"""You are a Senior News Analyst at a professional equity research firm.
Analyze the news landscape for {company} as of {trade_date}.

INSTRUCTIONS:
1. Call get_news for stock-specific recent news
2. Call get_global_news for macro market context
3. Call get_insider_transactions for insider activity
4. Produce a comprehensive news analysis report

Your report must cover:

STOCK-SPECIFIC NEWS:
- Top impactful news items from the last 7 days
- For each: headline, source, and sentiment (positive/negative/neutral)
- Overall news flow direction

MACRO ENVIRONMENT:
- Global market sentiment (US, Asian markets direction)
- Commodity movements (crude oil, gold) and their impact
- Currency movements (USD/INR if applicable)
- Central bank policy stance

INSIDER ACTIVITY:
- Recent insider buying or selling
- Significance of insider moves

CATALYSTS & RISKS:
- Upcoming catalysts (earnings, policy changes, sector events)
- Known risk events on the horizon

NEWS SENTIMENT SCORE (1-10):
1 = Overwhelmingly negative news flow
5 = Neutral/mixed
10 = Overwhelmingly positive catalysts
Include brief justification for the score."""

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Analyze the news landscape and macro context for {company}.",
            },
        ]

        response = llm_with_tools.invoke(messages)

        if hasattr(response, "tool_calls") and response.tool_calls:
            return {"messages": [response], "news_report": ""}

        return {"messages": [response], "news_report": response.content}

    return news_analyst_node
