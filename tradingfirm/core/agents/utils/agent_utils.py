"""Tool functions exposed to LangGraph ToolNodes.

These are the @tool-decorated functions that analyst agents call via function calling.
Each tool routes through the dataflows interface to the configured vendor.
"""

from langchain_core.tools import tool

from tradingfirm.core.dataflows.interface import route_to_vendor


@tool
def get_stock_data(symbol: str, days: int = 365) -> str:
    """Fetch OHLCV price data for a stock. Returns recent price history with
    open, high, low, close, volume data plus summary stats like 52-week
    high/low and average volume."""
    return route_to_vendor("get_stock_data", symbol, days)


@tool
def get_indicators(symbol: str) -> str:
    """Calculate technical indicators for a stock including moving averages
    (SMA, EMA), RSI, MACD, Bollinger Bands, ATR, Stochastic, volume analysis,
    and EMA stack alignment."""
    return route_to_vendor("get_indicators", symbol)


@tool
def get_fundamentals(symbol: str) -> str:
    """Get company fundamental data including valuation ratios (PE, PB, EV/EBITDA),
    profitability metrics (margins, ROE, ROA), growth rates, financial health
    (debt/equity, current ratio), dividends, and ownership breakdown."""
    return route_to_vendor("get_fundamentals", symbol)


@tool
def get_balance_sheet(symbol: str) -> str:
    """Get the most recent balance sheet data for a company including total assets,
    liabilities, equity, cash, and debt positions."""
    return route_to_vendor("get_balance_sheet", symbol)


@tool
def get_cashflow(symbol: str) -> str:
    """Get cash flow statement data including operating cash flow, investing
    activities, financing activities, and free cash flow."""
    return route_to_vendor("get_cashflow", symbol)


@tool
def get_income_statement(symbol: str) -> str:
    """Get income statement data including revenue, gross profit, operating income,
    net income, and per-share figures."""
    return route_to_vendor("get_income_statement", symbol)


@tool
def get_news(symbol: str) -> str:
    """Get recent news articles about a specific stock. Returns headlines,
    sources, and publication dates for the most recent articles."""
    return route_to_vendor("get_news", symbol)


@tool
def get_global_news() -> str:
    """Get global market snapshot including major indices (S&P 500, Nifty, Sensex),
    commodities (crude oil, gold), and currency movements (USD/INR)."""
    return route_to_vendor("get_global_news")


@tool
def get_insider_transactions(symbol: str) -> str:
    """Get recent insider buying and selling activity for a stock including
    insider names, transaction types, share counts, and dates."""
    return route_to_vendor("get_insider_transactions", symbol)


def build_instrument_context(symbol: str) -> str:
    """Build a brief context string about the instrument for agent prompts."""
    return f"You are analyzing {symbol}. This is a publicly traded stock."
