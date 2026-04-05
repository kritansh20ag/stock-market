"""Stock universe API routes."""

from fastapi import APIRouter, Query

router = APIRouter(prefix="/api/stocks", tags=["stocks"])

# In production, this comes from universe CSVs + Kite instruments.
# For now, a representative sample for the frontend to work with.
SAMPLE_UNIVERSE = [
    {"symbol": "TCS.NS", "name": "Tata Consultancy Services", "sector": "IT", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "RELIANCE.NS", "name": "Reliance Industries", "sector": "Energy", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "HDFCBANK.NS", "name": "HDFC Bank", "sector": "Banking", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "INFY.NS", "name": "Infosys", "sector": "IT", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "ICICIBANK.NS", "name": "ICICI Bank", "sector": "Banking", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "SBIN.NS", "name": "State Bank of India", "sector": "Banking", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "BHARTIARTL.NS", "name": "Bharti Airtel", "sector": "Telecom", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "ITC.NS", "name": "ITC Limited", "sector": "FMCG", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "KOTAKBANK.NS", "name": "Kotak Mahindra Bank", "sector": "Banking", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "LT.NS", "name": "Larsen & Toubro", "sector": "Infrastructure", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "BAJFINANCE.NS", "name": "Bajaj Finance", "sector": "Financial Services", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "MARUTI.NS", "name": "Maruti Suzuki", "sector": "Automotive", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "SUNPHARMA.NS", "name": "Sun Pharma", "sector": "Pharmaceuticals", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "TITAN.NS", "name": "Titan Company", "sector": "Consumer", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "WIPRO.NS", "name": "Wipro", "sector": "IT", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "HCLTECH.NS", "name": "HCL Technologies", "sector": "IT", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "ASIANPAINT.NS", "name": "Asian Paints", "sector": "Consumer", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "AXISBANK.NS", "name": "Axis Bank", "sector": "Banking", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "NTPC.NS", "name": "NTPC Limited", "sector": "Power", "index": "nifty200", "market_cap_bucket": "large"},
    {"symbol": "ULTRACEMCO.NS", "name": "UltraTech Cement", "sector": "Cement", "index": "nifty200", "market_cap_bucket": "large"},
    # Midcap samples
    {"symbol": "PERSISTENT.NS", "name": "Persistent Systems", "sector": "IT", "index": "midcap200", "market_cap_bucket": "mid"},
    {"symbol": "INDIANB.NS", "name": "Indian Bank", "sector": "Banking", "index": "midcap200", "market_cap_bucket": "mid"},
    {"symbol": "COFORGE.NS", "name": "Coforge", "sector": "IT", "index": "midcap200", "market_cap_bucket": "mid"},
    {"symbol": "JUBLFOOD.NS", "name": "Jubilant Foodworks", "sector": "Consumer", "index": "midcap200", "market_cap_bucket": "mid"},
    {"symbol": "AUROPHARMA.NS", "name": "Aurobindo Pharma", "sector": "Pharmaceuticals", "index": "midcap200", "market_cap_bucket": "mid"},
    # Smallcap samples
    {"symbol": "ROUTE.NS", "name": "Route Mobile", "sector": "IT", "index": "smallcap250", "market_cap_bucket": "small"},
    {"symbol": "CAMPUS.NS", "name": "Campus Activewear", "sector": "Consumer", "index": "smallcap250", "market_cap_bucket": "small"},
]


@router.get("")
async def list_stocks(index: str = Query(None)):
    """List stocks, optionally filtered by index category."""
    stocks = SAMPLE_UNIVERSE
    if index:
        stocks = [s for s in stocks if s["index"] == index]
    return stocks


@router.get("/search")
async def search_stocks(q: str = Query("", min_length=1)):
    """Search stocks by symbol or name."""
    query = q.lower()
    results = [
        s
        for s in SAMPLE_UNIVERSE
        if query in s["symbol"].lower() or query in s["name"].lower()
    ]
    return results[:20]
