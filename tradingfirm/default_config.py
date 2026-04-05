import os

DEFAULT_CONFIG = {
    "project_dir": os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
    "results_dir": os.getenv("TRADINGFIRM_RESULTS_DIR", "./results"),
    "data_cache_dir": os.path.join(
        os.path.abspath(os.path.join(os.path.dirname(__file__), ".")),
        "data/cache",
    ),
    # LLM settings
    "llm_provider": "anthropic",
    "deep_think_llm": "claude-sonnet-4-6",
    "quick_think_llm": "claude-haiku-4-5-20251001",
    "backend_url": None,
    # Debate and discussion settings
    "max_debate_rounds": 1,
    "max_risk_discuss_rounds": 1,
    "max_recur_limit": 100,
    # Output language for analyst reports and final decision
    # Internal agent debate stays in English for reasoning quality
    "output_language": "English",
    # Data vendor configuration
    # Category-level configuration (default for all tools in category)
    "data_vendors": {
        "core_stock_apis": "yfinance",
        "technical_indicators": "yfinance",
        "fundamental_data": "yfinance",
        "news_data": "yfinance",
    },
    # Tool-level configuration (takes precedence over category-level)
    "tool_vendors": {},
    # Neo4j Knowledge Graph
    "neo4j_uri": None,  # e.g., "neo4j+s://xxxxx.databases.neo4j.io" or "bolt://localhost:7687"
    "neo4j_user": "neo4j",
    "neo4j_password": None,  # Must be set via env
    "neo4j_database": "neo4j",
    "graph_enabled": True,  # Set False to skip Historian entirely
    "graph_ingestion_mode": "batch",  # "batch" (daily after close)
}
