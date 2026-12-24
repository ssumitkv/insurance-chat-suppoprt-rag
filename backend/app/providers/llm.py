from typing import Protocol

from langchain_core.language_models import BaseChatModel
from langchain_ollama import ChatOllama

from app.core.config import Settings, get_settings


class LLMProvider(Protocol):
    model_name: str

    def get_chat_model(self, streaming: bool = False) -> BaseChatModel: ...


class OllamaLLMProvider:
    def __init__(self, model: str, base_url: str, temperature: float = 0.0) -> None:
        self.model_name = model
        self.base_url = base_url
        self.temperature = temperature

    def get_chat_model(self, streaming: bool = False) -> BaseChatModel:
        return ChatOllama(
            model=self.model_name,
            base_url=self.base_url,
            temperature=self.temperature,
            streaming=streaming,
        )


class UnconfiguredCloudLLMProvider:
    """Typed extension stub for future OpenAI, AWS Bedrock, or Gemini integration."""

    def __init__(self, provider_name: str, model: str) -> None:
        self.provider_name = provider_name
        self.model_name = model

    def get_chat_model(self, streaming: bool = False) -> BaseChatModel:
        raise NotImplementedError(
            f"LLM provider '{self.provider_name}' is not configured in the MVP. "
            "Set LLM_PROVIDER=ollama to run locally without paid API keys."
        )


def get_llm_provider(settings: Settings | None = None) -> LLMProvider:
    cfg = settings or get_settings()
    if cfg.llm_provider == "ollama":
        return OllamaLLMProvider(
            model=cfg.llm_model,
            base_url=cfg.llm_base_url,
            temperature=cfg.llm_temperature,
        )
    return UnconfiguredCloudLLMProvider(provider_name=cfg.llm_provider, model=cfg.llm_model)
