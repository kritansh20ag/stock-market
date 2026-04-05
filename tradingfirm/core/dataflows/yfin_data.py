"""yFinance data provider — default implementation.

Works globally including Indian stocks via .NS suffix (e.g., TATAMOTORS.NS).
Provides OHLCV data, fundamentals, news, and basic technical indicators.
"""

from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import yfinance as yf


def get_stock_data(symbol: str, days: int = 365) -> str:
    """Fetch OHLCV price data from yFinance."""
    ticker = yf.Ticker(symbol)
    end = datetime.now()
    start = end - timedelta(days=days)

    df = ticker.history(start=start, end=end)

    if df.empty:
        return f"No price data found for {symbol}. Check if the symbol is correct."

    # Format recent data (last 30 days) for the LLM
    recent = df.tail(30)
    lines = [f"Stock Data for {symbol} — Last 30 trading days (of {len(df)} total):"]
    lines.append(f"{'Date':<12} {'Open':>10} {'High':>10} {'Low':>10} {'Close':>10} {'Volume':>12}")
    lines.append("-" * 68)

    for date, row in recent.iterrows():
        lines.append(
            f"{date.strftime('%Y-%m-%d'):<12} "
            f"{row['Open']:>10.2f} {row['High']:>10.2f} "
            f"{row['Low']:>10.2f} {row['Close']:>10.2f} "
            f"{row['Volume']:>12,.0f}"
        )

    # Add summary stats
    latest = df.iloc[-1]
    lines.append(f"\nCurrent Price: {latest['Close']:.2f}")
    lines.append(f"52-Week High: {df['High'].tail(252).max():.2f}")
    lines.append(f"52-Week Low: {df['Low'].tail(252).min():.2f}")
    lines.append(f"Average Volume (20d): {df['Volume'].tail(20).mean():,.0f}")

    return "\n".join(lines)


def get_indicators(symbol: str) -> str:
    """Calculate technical indicators from yFinance data."""
    ticker = yf.Ticker(symbol)
    df = ticker.history(period="1y")

    if df.empty:
        return f"No data to calculate indicators for {symbol}."

    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    volume = df["Volume"]

    # Moving Averages
    sma_20 = close.rolling(20).mean().iloc[-1]
    sma_50 = close.rolling(50).mean().iloc[-1]
    sma_200 = close.rolling(200).mean().iloc[-1] if len(close) >= 200 else None
    ema_10 = close.ewm(span=10).mean().iloc[-1]
    ema_20 = close.ewm(span=20).mean().iloc[-1]
    ema_50 = close.ewm(span=50).mean().iloc[-1]

    # RSI
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    rsi = (100 - (100 / (1 + rs))).iloc[-1]

    # MACD
    ema_12 = close.ewm(span=12).mean()
    ema_26 = close.ewm(span=26).mean()
    macd_line = ema_12 - ema_26
    signal_line = macd_line.ewm(span=9).mean()
    macd_hist = macd_line - signal_line

    # Bollinger Bands
    bb_mid = close.rolling(20).mean()
    bb_std = close.rolling(20).std()
    bb_upper = (bb_mid + 2 * bb_std).iloc[-1]
    bb_lower = (bb_mid - 2 * bb_std).iloc[-1]

    # ATR
    tr = pd.concat([
        high - low,
        (high - close.shift()).abs(),
        (low - close.shift()).abs(),
    ], axis=1).max(axis=1)
    atr = tr.rolling(14).mean().iloc[-1]

    # Volume analysis
    vol_avg_20 = volume.rolling(20).mean().iloc[-1]
    vol_ratio = volume.iloc[-1] / vol_avg_20 if vol_avg_20 > 0 else 0

    # VWMA
    vwma = ((close * volume).rolling(20).sum() / volume.rolling(20).sum()).iloc[-1]

    # Stochastic
    low_14 = low.rolling(14).min()
    high_14 = high.rolling(14).max()
    stoch_k = ((close - low_14) / (high_14 - low_14) * 100).iloc[-1]

    current_price = close.iloc[-1]

    lines = [f"Technical Indicators for {symbol}:"]
    lines.append(f"\nPrice: {current_price:.2f}")

    lines.append(f"\n--- Moving Averages ---")
    lines.append(f"SMA(20): {sma_20:.2f} ({'above' if current_price > sma_20 else 'below'} price)")
    lines.append(f"SMA(50): {sma_50:.2f} ({'above' if current_price > sma_50 else 'below'} price)")
    if sma_200:
        lines.append(f"SMA(200): {sma_200:.2f} ({'above' if current_price > sma_200 else 'below'} price)")
    lines.append(f"EMA(10): {ema_10:.2f}")
    lines.append(f"EMA(20): {ema_20:.2f}")
    lines.append(f"EMA(50): {ema_50:.2f}")

    # EMA stack
    if ema_20 > ema_50 and (sma_200 is None or ema_50 > sma_200):
        lines.append("EMA Stack: BULLISH (20 > 50 > 200)")
    elif ema_20 < ema_50:
        lines.append("EMA Stack: BEARISH (20 < 50)")
    else:
        lines.append("EMA Stack: MIXED")

    lines.append(f"\n--- Momentum ---")
    lines.append(f"RSI(14): {rsi:.1f} ({'Overbought' if rsi > 70 else 'Oversold' if rsi < 30 else 'Neutral'})")
    lines.append(f"MACD: {macd_line.iloc[-1]:.2f} | Signal: {signal_line.iloc[-1]:.2f} | Histogram: {macd_hist.iloc[-1]:.2f}")
    lines.append(f"MACD Crossover: {'Bullish' if macd_line.iloc[-1] > signal_line.iloc[-1] else 'Bearish'}")
    lines.append(f"Stochastic %K(14): {stoch_k:.1f}")

    lines.append(f"\n--- Volatility ---")
    lines.append(f"Bollinger Upper: {bb_upper:.2f}")
    lines.append(f"Bollinger Mid: {bb_mid.iloc[-1]:.2f}")
    lines.append(f"Bollinger Lower: {bb_lower:.2f}")
    lines.append(f"ATR(14): {atr:.2f}")

    lines.append(f"\n--- Volume ---")
    lines.append(f"Current Volume: {volume.iloc[-1]:,.0f}")
    lines.append(f"Avg Volume (20d): {vol_avg_20:,.0f}")
    lines.append(f"Volume Ratio: {vol_ratio:.2f}x {'(SURGE)' if vol_ratio > 1.5 else '(normal)'}")
    lines.append(f"VWMA(20): {vwma:.2f}")

    return "\n".join(lines)


def get_fundamentals(symbol: str) -> str:
    """Get company fundamentals from yFinance."""
    ticker = yf.Ticker(symbol)
    info = ticker.info

    if not info or info.get("regularMarketPrice") is None:
        return f"No fundamental data found for {symbol}."

    lines = [f"Fundamentals for {symbol} ({info.get('longName', 'N/A')}):"]
    lines.append(f"Sector: {info.get('sector', 'N/A')} | Industry: {info.get('industry', 'N/A')}")
    lines.append(f"Market Cap: {info.get('marketCap', 'N/A'):,}" if isinstance(info.get('marketCap'), (int, float)) else f"Market Cap: N/A")

    lines.append(f"\n--- Valuation ---")
    lines.append(f"P/E (Trailing): {info.get('trailingPE', 'N/A')}")
    lines.append(f"P/E (Forward): {info.get('forwardPE', 'N/A')}")
    lines.append(f"P/B Ratio: {info.get('priceToBook', 'N/A')}")
    lines.append(f"EV/EBITDA: {info.get('enterpriseToEbitda', 'N/A')}")
    lines.append(f"PEG Ratio: {info.get('pegRatio', 'N/A')}")

    lines.append(f"\n--- Profitability ---")
    lines.append(f"Profit Margin: {_fmt_pct(info.get('profitMargins'))}")
    lines.append(f"Operating Margin: {_fmt_pct(info.get('operatingMargins'))}")
    lines.append(f"ROE: {_fmt_pct(info.get('returnOnEquity'))}")
    lines.append(f"ROA: {_fmt_pct(info.get('returnOnAssets'))}")

    lines.append(f"\n--- Growth ---")
    lines.append(f"Revenue Growth (YoY): {_fmt_pct(info.get('revenueGrowth'))}")
    lines.append(f"Earnings Growth (YoY): {_fmt_pct(info.get('earningsGrowth'))}")

    lines.append(f"\n--- Financial Health ---")
    lines.append(f"Debt/Equity: {info.get('debtToEquity', 'N/A')}")
    lines.append(f"Current Ratio: {info.get('currentRatio', 'N/A')}")
    lines.append(f"Free Cash Flow: {info.get('freeCashflow', 'N/A'):,}" if isinstance(info.get('freeCashflow'), (int, float)) else f"Free Cash Flow: N/A")
    lines.append(f"Total Cash: {info.get('totalCash', 'N/A'):,}" if isinstance(info.get('totalCash'), (int, float)) else f"Total Cash: N/A")
    lines.append(f"Total Debt: {info.get('totalDebt', 'N/A'):,}" if isinstance(info.get('totalDebt'), (int, float)) else f"Total Debt: N/A")

    lines.append(f"\n--- Dividends ---")
    lines.append(f"Dividend Yield: {_fmt_pct(info.get('dividendYield'))}")
    lines.append(f"Payout Ratio: {_fmt_pct(info.get('payoutRatio'))}")

    lines.append(f"\n--- Ownership ---")
    lines.append(f"Insider Holding: {_fmt_pct(info.get('heldPercentInsiders'))}")
    lines.append(f"Institutional Holding: {_fmt_pct(info.get('heldPercentInstitutions'))}")

    return "\n".join(lines)


def get_balance_sheet(symbol: str) -> str:
    """Get balance sheet data from yFinance."""
    ticker = yf.Ticker(symbol)
    bs = ticker.balance_sheet

    if bs is None or bs.empty:
        return f"No balance sheet data found for {symbol}."

    lines = [f"Balance Sheet for {symbol} (most recent filing):"]
    recent = bs.iloc[:, 0]

    for key in recent.index:
        val = recent[key]
        if pd.notna(val):
            lines.append(f"  {key}: {val:,.0f}" if isinstance(val, (int, float)) else f"  {key}: {val}")

    return "\n".join(lines)


def get_cashflow(symbol: str) -> str:
    """Get cash flow statement data from yFinance."""
    ticker = yf.Ticker(symbol)
    cf = ticker.cashflow

    if cf is None or cf.empty:
        return f"No cash flow data found for {symbol}."

    lines = [f"Cash Flow Statement for {symbol} (most recent filing):"]
    recent = cf.iloc[:, 0]

    for key in recent.index:
        val = recent[key]
        if pd.notna(val):
            lines.append(f"  {key}: {val:,.0f}" if isinstance(val, (int, float)) else f"  {key}: {val}")

    return "\n".join(lines)


def get_income_statement(symbol: str) -> str:
    """Get income statement data from yFinance."""
    ticker = yf.Ticker(symbol)
    inc = ticker.income_stmt

    if inc is None or inc.empty:
        return f"No income statement data found for {symbol}."

    lines = [f"Income Statement for {symbol} (most recent filing):"]
    recent = inc.iloc[:, 0]

    for key in recent.index:
        val = recent[key]
        if pd.notna(val):
            lines.append(f"  {key}: {val:,.0f}" if isinstance(val, (int, float)) else f"  {key}: {val}")

    return "\n".join(lines)


def get_news(symbol: str) -> str:
    """Get recent news from yFinance."""
    ticker = yf.Ticker(symbol)
    news = ticker.news

    if not news:
        return f"No recent news found for {symbol}."

    lines = [f"Recent News for {symbol}:"]
    for i, item in enumerate(news[:10], 1):
        title = item.get("title", "No title")
        publisher = item.get("publisher", "Unknown")
        pub_date = item.get("providerPublishTime", "")
        if isinstance(pub_date, (int, float)):
            pub_date = datetime.fromtimestamp(pub_date).strftime("%Y-%m-%d")
        lines.append(f"\n{i}. {title}")
        lines.append(f"   Source: {publisher} | Date: {pub_date}")

    return "\n".join(lines)


def get_global_news() -> str:
    """Get global market news via yFinance market indices."""
    indices = {
        "^GSPC": "S&P 500",
        "^DJI": "Dow Jones",
        "^NSEI": "Nifty 50",
        "^BSESN": "Sensex",
        "CL=F": "Crude Oil",
        "GC=F": "Gold",
        "USDINR=X": "USD/INR",
    }

    lines = ["Global Market Snapshot:"]
    for symbol, name in indices.items():
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="5d")
            if not hist.empty:
                latest = hist["Close"].iloc[-1]
                prev = hist["Close"].iloc[-2] if len(hist) >= 2 else latest
                change_pct = (latest - prev) / prev * 100
                lines.append(f"  {name}: {latest:.2f} ({change_pct:+.2f}%)")
        except Exception:
            continue

    return "\n".join(lines)


def get_insider_transactions(symbol: str) -> str:
    """Get insider transaction data from yFinance."""
    ticker = yf.Ticker(symbol)

    try:
        insiders = ticker.insider_transactions
        if insiders is None or insiders.empty:
            return f"No insider transaction data found for {symbol}."

        lines = [f"Insider Transactions for {symbol}:"]
        for _, row in insiders.head(10).iterrows():
            insider = row.get("Insider", "Unknown")
            transaction = row.get("Transaction", "Unknown")
            shares = row.get("Shares", "N/A")
            date = row.get("Start Date", "N/A")
            lines.append(f"  {date} | {insider} | {transaction} | {shares} shares")

        return "\n".join(lines)
    except Exception:
        return f"Insider transaction data not available for {symbol}."


def _fmt_pct(val) -> str:
    """Format a decimal as percentage string."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    if isinstance(val, (int, float)):
        return f"{val * 100:.1f}%"
    return str(val)
