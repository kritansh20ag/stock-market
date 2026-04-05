"""All agent create_* functions exported from here."""

from tradingfirm.core.agents.analysts import (
    create_fundamentals_analyst,
    create_market_analyst,
    create_news_analyst,
    create_social_media_analyst,
)
from tradingfirm.core.agents.managers import (
    create_portfolio_manager,
    create_research_manager,
)
from tradingfirm.core.agents.researchers import (
    create_bear_researcher,
    create_bull_researcher,
    create_market_historian,
)
from tradingfirm.core.agents.risk_mgmt import (
    create_aggressive_debator,
    create_conservative_debator,
    create_neutral_debator,
)
from tradingfirm.core.agents.trader import create_trader
from tradingfirm.core.graph.setup import create_msg_delete

__all__ = [
    # Analysts
    "create_market_analyst",
    "create_fundamentals_analyst",
    "create_news_analyst",
    "create_social_media_analyst",
    # Researchers
    "create_bull_researcher",
    "create_bear_researcher",
    "create_market_historian",
    # Managers
    "create_research_manager",
    "create_portfolio_manager",
    # Trader
    "create_trader",
    # Risk
    "create_aggressive_debator",
    "create_conservative_debator",
    "create_neutral_debator",
    # Utils
    "create_msg_delete",
]
