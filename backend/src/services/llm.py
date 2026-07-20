"""LLM provider management and model configuration."""
from typing import Optional, Dict, Any, AsyncGenerator
from enum import Enum
import asyncio

from langchain_anthropic import ChatAnthropic
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.callbacks import CallbackManager

from src.config.settings import get_settings
from src.utils.logging import get_logger

logger = get_logger(__name__)


class LLMProvider(str, Enum):
    """Supported LLM providers."""
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GOOGLE = "google"
    OLLAMA = "ollama"


class LLMService:
    """Service for managing LLM interactions."""

    def __init__(self):
        self.settings = get_settings()
        self._models: Dict[str, BaseChatModel] = {}

    def get_model(self, provider: Optional[str] = None) -> BaseChatModel:
        """Get or create LLM model instance."""
        provider = provider or self.settings.default_llm_provider

        if provider in self._models:
            return self._models[provider]

        model = self._create_model(provider)
        self._models[provider] = model
        return model

    def _create_model(self, provider: str) -> BaseChatModel:
        """Create model instance for provider."""
        if provider == LLMProvider.ANTHROPIC:
            if not self.settings.anthropic_api_key:
                raise ValueError("Anthropic API key not configured")
            return ChatAnthropic(
                model=self.settings.anthropic_model,
                anthropic_api_key=self.settings.anthropic_api_key,
                temperature=0.1,
                max_tokens=4096,
                timeout=60,
            )

        elif provider == LLMProvider.OPENAI:
            if not self.settings.openai_api_key:
                raise ValueError("OpenAI API key not configured")
            return ChatOpenAI(
                model=self.settings.openai_model,
                api_key=self.settings.openai_api_key,
                temperature=0.1,
                max_tokens=4096,
                timeout=60,
            )

        elif provider == LLMProvider.GOOGLE:
            if not self.settings.google_api_key:
                raise ValueError("Google API key not configured")
            return ChatGoogleGenerativeAI(
                model=self.settings.google_model,
                google_api_key=self.settings.google_api_key,
                temperature=0.1,
                max_output_tokens=4096,
            )

        elif provider == LLMProvider.OLLAMA:
            from langchain_community.chat_models import ChatOllama
            return ChatOllama(
                model=self.settings.ollama_model,
                base_url=self.settings.ollama_base_url,
                temperature=0.1,
            )

        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

    async def generate(
        self,
        messages: list[Dict[str, str]],
        provider: Optional[str] = None,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
    ) -> str:
        """Generate completion from messages."""
        model = self.get_model(provider)

        if temperature is not None:
            model = model.with_config(temperature=temperature)

        langchain_messages = []
        if system_prompt:
            langchain_messages.append(SystemMessage(content=system_prompt))

        for msg in messages:
            if msg["role"] == "user":
                langchain_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                langchain_messages.append(AIMessage(content=msg["content"]))

        try:
            response = await model.ainvoke(langchain_messages)
            return response.content
        except Exception as e:
            logger.error("llm_generation_failed", error=str(e), provider=provider)
            raise

    async def generate_stream(
        self,
        messages: list[Dict[str, str]],
        provider: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """Stream completion from messages."""
        model = self.get_model(provider)

        langchain_messages = []
        if system_prompt:
            langchain_messages.append(SystemMessage(content=system_prompt))

        for msg in messages:
            if msg["role"] == "user":
                langchain_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                langchain_messages.append(AIMessage(content=msg["content"]))

        try:
            async for chunk in model.astream(langchain_messages):
                if chunk.content:
                    yield chunk.content
        except Exception as e:
            logger.error("llm_stream_failed", error=str(e), provider=provider)
            raise

    async def generate_structured(
        self,
        messages: list[Dict[str, str]],
        output_schema: type,
        provider: Optional[str] = None,
        system_prompt: Optional[str] = None,
    ) -> Any:
        """Generate structured output using JSON schema."""
        model = self.get_model(provider)

        # Bind JSON output format
        structured_model = model.with_structured_output(output_schema)

        langchain_messages = []
        if system_prompt:
            langchain_messages.append(SystemMessage(content=system_prompt))

        for msg in messages:
            if msg["role"] == "user":
                langchain_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                langchain_messages.append(AIMessage(content=msg["content"]))

        try:
            response = await structured_model.ainvoke(langchain_messages)
            return response
        except Exception as e:
            logger.error("llm_structured_generation_failed", error=str(e))
            raise


# Singleton instance
_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get LLM service singleton."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
