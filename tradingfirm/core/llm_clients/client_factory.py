import os


class LLMClient:
    """Wrapper around a LangChain chat model."""

    def __init__(self, llm):
        self._llm = llm

    def get_llm(self):
        return self._llm


def create_llm_client(
    provider: str = "anthropic",
    model: str = None,
    base_url: str = None,
    **kwargs,
) -> LLMClient:
    """Create a LangChain-compatible LLM client for the given provider.

    Args:
        provider: One of "anthropic", "openai", "google", "ollama"
        model: Model name/ID
        base_url: Optional custom API endpoint
        **kwargs: Additional provider-specific arguments (callbacks, etc.)
    """
    provider = provider.lower()

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        llm = ChatAnthropic(
            model=model or "claude-haiku-4-5-20251001",
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            max_tokens=4096,
            temperature=0.3,
            **({"base_url": base_url} if base_url else {}),
            **kwargs,
        )

    elif provider == "openai":
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            model=model or "gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY"),
            temperature=0.3,
            **({"base_url": base_url} if base_url else {}),
            **kwargs,
        )

    elif provider == "ollama":
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            model=model or "llama3",
            base_url=base_url or "http://localhost:11434/v1",
            api_key="ollama",
            temperature=0.3,
            **kwargs,
        )

    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

    return LLMClient(llm)
