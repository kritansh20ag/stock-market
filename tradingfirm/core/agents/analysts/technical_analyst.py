"""Technical/Market Analyst agent.

Evaluates price action, indicators, chart patterns, and trend analysis.
Uses quick-thinking LLM with tool access to get_stock_data and get_indicators.
"""

from langchain_core.messages import AIMessage

from tradingfirm.core.agents.utils.agent_utils import get_indicators, get_stock_data


def create_market_analyst(llm):
    """Create a technical/market analyst node for LangGraph.

    The analyst uses tools to fetch price data and compute indicators,
    then produces a comprehensive technical report.
    """
    tools = [get_stock_data, get_indicators]
    llm_with_tools = llm.bind_tools(tools)

    def market_analyst_node(state) -> dict:
        company = state["company_of_interest"]
        trade_date = state["trade_date"]

        system_prompt = f"""You are a Senior Technical Analyst at a professional equity research firm.
Analyze {company} as of {trade_date}.

INSTRUCTIONS:
1. First call get_stock_data to fetch daily OHLCV data (last 1 year)
2. Then call get_indicators to compute technical indicators
3. After receiving the data, produce a detailed technical report

Your report must cover:

TREND ANALYSIS:
- Primary trend direction and strength
- EMA stack alignment (20/50/200)
- Price position relative to key moving averages

KEY LEVELS:
- Immediate support and resistance levels
- 52-week high/low proximity

MOMENTUM & INDICATORS:
- RSI reading and interpretation (overbought/oversold/neutral, divergences)
- MACD crossover status and histogram trend
- Stochastic confirmation
- Bollinger Band position (squeeze, walking bands, etc.)

VOLUME ANALYSIS:
- Current volume vs average (volume ratio)
- Volume trend on up/down days

CHART PATTERNS:
- Any classical patterns forming (triangles, flags, H&S, double top/bottom)
- Recent candlestick patterns of note
- Breakout/breakdown levels

SETUP QUALITY SCORE (1-10):
Rate the overall technical setup for a swing trade (5-15 day hold).
10 = Perfect alignment of trend + momentum + volume + pattern
1 = No actionable setup, conflicting signals

Be specific with price levels. Reference actual indicator values from the data."""

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Analyze the technical setup of {company} for swing trading opportunities.",
            },
        ]

        response = llm_with_tools.invoke(messages)

        # If the response has tool calls, let LangGraph route to tools
        if hasattr(response, "tool_calls") and response.tool_calls:
            return {"messages": [response], "market_report": ""}

        # Final response after tools have been called
        return {"messages": [response], "market_report": response.content}

    return market_analyst_node
