"""Fundamental Analyst agent.

Evaluates company financials, valuation ratios, balance sheet health,
growth metrics, and institutional activity.
Uses quick-thinking LLM with tool access to fundamental data.
"""

from tradingfirm.core.agents.utils.agent_utils import (
    get_balance_sheet,
    get_cashflow,
    get_fundamentals,
    get_income_statement,
)


def create_fundamentals_analyst(llm):
    """Create a fundamental analyst node for LangGraph."""
    tools = [get_fundamentals, get_balance_sheet, get_cashflow, get_income_statement]
    llm_with_tools = llm.bind_tools(tools)

    def fundamentals_analyst_node(state) -> dict:
        company = state["company_of_interest"]
        trade_date = state["trade_date"]

        system_prompt = f"""You are a Senior Fundamental Analyst at a professional equity research firm.
Analyze {company} as of {trade_date}.

INSTRUCTIONS:
1. Call get_fundamentals for valuation and profitability metrics
2. Call get_balance_sheet for balance sheet data
3. Call get_cashflow for cash flow data
4. Call get_income_statement for revenue and earnings data
5. Produce a comprehensive fundamental report

Your report must cover:

VALUATION:
- P/E ratio vs historical norms — overvalued or undervalued?
- P/B ratio assessment
- EV/EBITDA comparison context
- PEG ratio (growth-adjusted)

FINANCIAL HEALTH:
- Revenue growth trend (YoY)
- Profit margins (operating, net) — improving or declining?
- ROE and ROCE levels
- Debt/Equity ratio — leveraged or clean balance sheet?
- Free Cash Flow trend
- Current ratio and liquidity

GROWTH STORY:
- Revenue trajectory
- Earnings growth momentum
- Capital allocation decisions

RED FLAGS:
- High debt levels
- Declining margins
- Negative free cash flow
- Insider selling

OWNERSHIP:
- Institutional vs insider holding levels
- Any notable changes

FUNDAMENTAL VERDICT:
supports_trade: true/false — Does the fundamental picture support a swing trade?
Explain in 2-3 sentences why fundamentals support or oppose the trade."""

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Analyze the fundamental health and valuation of {company}.",
            },
        ]

        response = llm_with_tools.invoke(messages)

        if hasattr(response, "tool_calls") and response.tool_calls:
            return {"messages": [response], "fundamentals_report": ""}

        return {"messages": [response], "fundamentals_report": response.content}

    return fundamentals_analyst_node
