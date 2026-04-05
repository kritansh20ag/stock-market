"""Canonical entity alias map for entity resolution.

Maps common names, abbreviations, and variations to canonical graph node identifiers.
Used during LLM quad extraction to avoid duplicate nodes in the graph.
"""

# Company aliases → canonical NSE symbol
COMPANY_ALIASES = {
    # Large caps (Nifty 50)
    "tata motors": "TATAMOTORS.NS",
    "tatamotors": "TATAMOTORS.NS",
    "tata motor": "TATAMOTORS.NS",
    "reliance": "RELIANCE.NS",
    "reliance industries": "RELIANCE.NS",
    "ril": "RELIANCE.NS",
    "tcs": "TCS.NS",
    "tata consultancy": "TCS.NS",
    "infosys": "INFY.NS",
    "infy": "INFY.NS",
    "hdfc bank": "HDFCBANK.NS",
    "hdfcbank": "HDFCBANK.NS",
    "icici bank": "ICICIBANK.NS",
    "icicibank": "ICICIBANK.NS",
    "sbi": "SBIN.NS",
    "state bank": "SBIN.NS",
    "state bank of india": "SBIN.NS",
    "kotak": "KOTAKBANK.NS",
    "kotak bank": "KOTAKBANK.NS",
    "kotak mahindra": "KOTAKBANK.NS",
    "bajaj finance": "BAJFINANCE.NS",
    "bajfinance": "BAJFINANCE.NS",
    "wipro": "WIPRO.NS",
    "hcl tech": "HCLTECH.NS",
    "hcltech": "HCLTECH.NS",
    "itc": "ITC.NS",
    "hindustan unilever": "HINDUNILVR.NS",
    "hul": "HINDUNILVR.NS",
    "asian paints": "ASIANPAINT.NS",
    "maruti": "MARUTI.NS",
    "maruti suzuki": "MARUTI.NS",
    "bharti airtel": "BHARTIARTL.NS",
    "airtel": "BHARTIARTL.NS",
    "l&t": "LT.NS",
    "larsen": "LT.NS",
    "larsen & toubro": "LT.NS",
    "sun pharma": "SUNPHARMA.NS",
    "titan": "TITAN.NS",
    "adani enterprises": "ADANIENT.NS",
    "adani ports": "ADANIPORTS.NS",
    "power grid": "POWERGRID.NS",
    "ntpc": "NTPC.NS",
    "ultratech": "ULTRACEMCO.NS",
    "ultratech cement": "ULTRACEMCO.NS",
    "axis bank": "AXISBANK.NS",
    "tech mahindra": "TECHM.NS",
    "m&m": "M&M.NS",
    "mahindra": "M&M.NS",
    "mahindra & mahindra": "M&M.NS",
}

# Macro indicators
MACRO_ALIASES = {
    "rbi": "RBI_REPO_RATE",
    "reserve bank": "RBI_REPO_RATE",
    "reserve bank of india": "RBI_REPO_RATE",
    "repo rate": "RBI_REPO_RATE",
    "fed": "US_FED_RATE",
    "federal reserve": "US_FED_RATE",
    "fed rate": "US_FED_RATE",
    "federal funds rate": "US_FED_RATE",
    "crude": "CRUDE_OIL",
    "crude oil": "CRUDE_OIL",
    "brent": "CRUDE_OIL",
    "brent crude": "CRUDE_OIL",
    "wti": "CRUDE_OIL",
    "gold": "GOLD",
    "silver": "SILVER",
    "inflation": "CPI_INDIA",
    "cpi": "CPI_INDIA",
    "india cpi": "CPI_INDIA",
    "us cpi": "CPI_US",
    "rupee": "USD_INR",
    "inr": "USD_INR",
    "dollar rupee": "USD_INR",
    "usd/inr": "USD_INR",
    "fii": "FII_FLOWS",
    "foreign institutional": "FII_FLOWS",
    "dii": "DII_FLOWS",
    "domestic institutional": "DII_FLOWS",
    "gdp": "GDP_INDIA",
    "india gdp": "GDP_INDIA",
    "us gdp": "GDP_US",
    "vix": "INDIA_VIX",
    "india vix": "INDIA_VIX",
}

# Index aliases
INDEX_ALIASES = {
    "nifty": "^NSEI",
    "nifty 50": "^NSEI",
    "nifty50": "^NSEI",
    "sensex": "^BSESN",
    "bse": "^BSESN",
    "bank nifty": "^NSEBANK",
    "nifty bank": "^NSEBANK",
    "banknifty": "^NSEBANK",
    "nifty it": "^CNXIT",
    "nifty auto": "^CNXAUTO",
    "nifty pharma": "^CNXPHARMA",
    "s&p 500": "^GSPC",
    "s&p500": "^GSPC",
    "dow jones": "^DJI",
    "nasdaq": "^IXIC",
}

# Sector aliases
SECTOR_ALIASES = {
    "it": "Information Technology",
    "information technology": "Information Technology",
    "tech": "Information Technology",
    "technology": "Information Technology",
    "banking": "Banking",
    "banks": "Banking",
    "financial": "Financial Services",
    "finance": "Financial Services",
    "nbfc": "Financial Services",
    "auto": "Automotive",
    "automobile": "Automotive",
    "automotive": "Automotive",
    "pharma": "Pharmaceuticals",
    "pharmaceutical": "Pharmaceuticals",
    "healthcare": "Healthcare",
    "fmcg": "FMCG",
    "consumer goods": "FMCG",
    "consumer": "FMCG",
    "energy": "Energy",
    "oil & gas": "Energy",
    "oil and gas": "Energy",
    "metal": "Metals & Mining",
    "metals": "Metals & Mining",
    "mining": "Metals & Mining",
    "steel": "Metals & Mining",
    "realty": "Real Estate",
    "real estate": "Real Estate",
    "infra": "Infrastructure",
    "infrastructure": "Infrastructure",
    "cement": "Cement",
    "telecom": "Telecom",
    "telecommunications": "Telecom",
    "media": "Media & Entertainment",
    "power": "Power",
    "utilities": "Power",
}

# All aliases combined for lookup
ALL_ALIASES = {
    **{k: ("Company", v) for k, v in COMPANY_ALIASES.items()},
    **{k: ("MacroIndicator", v) for k, v in MACRO_ALIASES.items()},
    **{k: ("Index", v) for k, v in INDEX_ALIASES.items()},
    **{k: ("Sector", v) for k, v in SECTOR_ALIASES.items()},
}


def resolve_entity(raw_name: str) -> tuple[str, str] | None:
    """Resolve a raw entity mention to (entity_type, canonical_name).

    Returns None if no match found.
    """
    normalized = raw_name.strip().lower()
    result = ALL_ALIASES.get(normalized)
    if result:
        return result
    return None
