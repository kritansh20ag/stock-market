"""Data vendor configuration for the dataflows layer."""

from tradingfirm.default_config import DEFAULT_CONFIG

_config = DEFAULT_CONFIG.copy()


def set_config(config: dict):
    """Update the dataflows config (called by TradingAgentsGraph on init)."""
    global _config
    _config = config


def get_config() -> dict:
    return _config
