"""Data vendor abstraction layer.

Routes data requests to the configured vendor (yfinance by default).
New vendors (Kite Connect, NewsData, etc.) can be plugged in without
changing any agent code — just add a new module and update the config.
"""

from tradingfirm.core.dataflows import yfin_data
from tradingfirm.core.dataflows.config import get_config

# Maps tool categories to the methods they contain
TOOLS_CATEGORIES = {
    "core_stock_apis": ["get_stock_data"],
    "technical_indicators": ["get_indicators"],
    "fundamental_data": [
        "get_fundamentals",
        "get_balance_sheet",
        "get_cashflow",
        "get_income_statement",
    ],
    "news_data": [
        "get_news",
        "get_global_news",
        "get_insider_transactions",
    ],
}

# Maps vendor names to their implementation modules
VENDOR_MODULES = {
    "yfinance": yfin_data,
}


def _get_category_for_method(method: str) -> str:
    """Find which category a method belongs to."""
    for category, methods in TOOLS_CATEGORIES.items():
        if method in methods:
            return category
    return "core_stock_apis"


def _get_vendor_module(method: str):
    """Get the implementation module for a method based on config."""
    config = get_config()

    # Check tool-level override first
    vendor_name = config.get("tool_vendors", {}).get(method)

    # Fall back to category-level config
    if not vendor_name:
        category = _get_category_for_method(method)
        vendor_name = config.get("data_vendors", {}).get(category, "yfinance")

    module = VENDOR_MODULES.get(vendor_name)
    if module is None:
        raise ValueError(f"Unknown data vendor: {vendor_name}")

    return module


def route_to_vendor(method: str, *args, **kwargs):
    """Route a data request to the configured vendor implementation."""
    module = _get_vendor_module(method)
    func = getattr(module, method, None)

    if func is None:
        raise ValueError(f"Method '{method}' not found in vendor module")

    return func(*args, **kwargs)
