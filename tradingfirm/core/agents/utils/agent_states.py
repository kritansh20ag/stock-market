from typing import Annotated

from langgraph.graph import MessagesState
from typing_extensions import TypedDict


class InvestDebateState(TypedDict):
    """State for the bull/bear investment debate."""

    bull_history: Annotated[str, "Bullish conversation history"]
    bear_history: Annotated[str, "Bearish conversation history"]
    historian_history: Annotated[str, "Market historian's historical context"]
    history: Annotated[str, "Full debate conversation history"]
    current_response: Annotated[str, "Latest response in the debate"]
    judge_decision: Annotated[str, "Research manager's final verdict"]
    count: Annotated[int, "Number of debate turns completed"]


class RiskDebateState(TypedDict):
    """State for the risk management debate."""

    aggressive_history: Annotated[str, "Aggressive analyst's conversation history"]
    conservative_history: Annotated[str, "Conservative analyst's conversation history"]
    neutral_history: Annotated[str, "Neutral analyst's conversation history"]
    history: Annotated[str, "Full risk debate conversation history"]
    latest_speaker: Annotated[str, "Which analyst spoke last"]
    current_aggressive_response: Annotated[str, "Latest aggressive analyst response"]
    current_conservative_response: Annotated[str, "Latest conservative analyst response"]
    current_neutral_response: Annotated[str, "Latest neutral analyst response"]
    judge_decision: Annotated[str, "Portfolio manager's final decision"]
    count: Annotated[int, "Number of risk debate turns completed"]


class AgentState(MessagesState):
    """Main state that flows through the entire LangGraph pipeline."""

    company_of_interest: Annotated[str, "Stock symbol being analyzed"]
    trade_date: Annotated[str, "Date of analysis (YYYY-MM-DD)"]
    sender: Annotated[str, "Agent that sent this message"]

    # Analyst reports — each written by exactly one analyst node
    market_report: Annotated[str, "Technical/market analyst's report"]
    sentiment_report: Annotated[str, "Sentiment analyst's report"]
    news_report: Annotated[str, "News analyst's report"]
    fundamentals_report: Annotated[str, "Fundamental analyst's report"]

    # Debate states
    investment_debate_state: Annotated[
        InvestDebateState, "Current state of the bull/bear investment debate"
    ]
    risk_debate_state: Annotated[
        RiskDebateState, "Current state of the risk management debate"
    ]

    # Decision outputs
    investment_plan: Annotated[str, "Research manager's investment plan"]
    trader_investment_plan: Annotated[str, "Trader's concrete trade proposal"]
    final_trade_decision: Annotated[str, "Portfolio manager's final trade decision"]
