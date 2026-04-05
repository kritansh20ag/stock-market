"""Sentiment Analyst agent.

Gauges market mood, social sentiment, and crowd positioning.
Uses quick-thinking LLM with tool access to news for sentiment signals.
"""

from tradingfirm.core.agents.utils.agent_utils import get_news


def create_social_media_analyst(llm):
    """Create a sentiment/social media analyst node for LangGraph."""
    tools = [get_news]
    llm_with_tools = llm.bind_tools(tools)

    def sentiment_analyst_node(state) -> dict:
        company = state["company_of_interest"]
        trade_date = state["trade_date"]

        system_prompt = f"""You are a Senior Sentiment Analyst at a professional equity research firm.
Gauge the overall market sentiment for {company} as of {trade_date}.

INSTRUCTIONS:
1. Call get_news to gather recent news and sentiment signals
2. Analyze the overall sentiment picture
3. Produce a comprehensive sentiment report

Your report must cover:

NEWS SENTIMENT:
- Overall tone of recent news coverage (bullish/bearish/neutral)
- Key sentiment drivers from headlines
- Media attention level (high coverage vs. quiet)

MARKET MOOD:
- Is the broader market in risk-on or risk-off mode?
- Sector sentiment — is this sector favored or out of favor?
- Any fear/greed extremes?

CROWD POSITIONING:
- Based on news flow, what's the likely retail sentiment?
- Any signs of euphoria (contrarian sell signal)?
- Any signs of excessive pessimism (contrarian buy signal)?

SMART MONEY SIGNALS:
- Any institutional activity hints from news
- Large block deals or bulk deals mentioned
- Analyst upgrades or downgrades

CONTRARIAN ANALYSIS:
- Is sentiment too one-sided?
- What would the contrarian view be?

SENTIMENT SCORE (1-10):
1 = Extreme fear / overwhelming negative sentiment
5 = Neutral / balanced
10 = Extreme greed / euphoria
Include justification."""

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Analyze the sentiment landscape for {company}.",
            },
        ]

        response = llm_with_tools.invoke(messages)

        if hasattr(response, "tool_calls") and response.tool_calls:
            return {"messages": [response], "sentiment_report": ""}

        return {"messages": [response], "sentiment_report": response.content}

    return sentiment_analyst_node
