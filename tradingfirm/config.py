import os

from dotenv import load_dotenv

from tradingfirm.default_config import DEFAULT_CONFIG


def load_config(env_path: str = None) -> dict:
    """Load configuration from .env file merged with defaults."""
    if env_path:
        load_dotenv(env_path)
    else:
        load_dotenv()

    config = DEFAULT_CONFIG.copy()

    # Override from environment variables
    env_overrides = {
        "llm_provider": "TRADINGFIRM_LLM_PROVIDER",
        "deep_think_llm": "TRADINGFIRM_DEEP_MODEL",
        "quick_think_llm": "TRADINGFIRM_QUICK_MODEL",
        "backend_url": "TRADINGFIRM_BACKEND_URL",
        "output_language": "TRADINGFIRM_OUTPUT_LANGUAGE",
    }

    for config_key, env_key in env_overrides.items():
        val = os.getenv(env_key)
        if val is not None:
            config[config_key] = val

    # Integer overrides
    int_overrides = {
        "max_debate_rounds": "TRADINGFIRM_MAX_DEBATE_ROUNDS",
        "max_risk_discuss_rounds": "TRADINGFIRM_MAX_RISK_ROUNDS",
        "max_recur_limit": "TRADINGFIRM_MAX_RECUR_LIMIT",
    }

    for config_key, env_key in int_overrides.items():
        val = os.getenv(env_key)
        if val is not None:
            config[config_key] = int(val)

    # Neo4j overrides
    neo4j_overrides = {
        "neo4j_uri": "NEO4J_URI",
        "neo4j_user": "NEO4J_USER",
        "neo4j_password": "NEO4J_PASSWORD",
        "neo4j_database": "NEO4J_DATABASE",
    }

    for config_key, env_key in neo4j_overrides.items():
        val = os.getenv(env_key)
        if val is not None:
            config[config_key] = val

    # Boolean overrides
    graph_enabled = os.getenv("TRADINGFIRM_GRAPH_ENABLED")
    if graph_enabled is not None:
        config["graph_enabled"] = graph_enabled.lower() in ("true", "1", "yes")

    return config
