"""
Curio AI Engine — Abstract Base AI Provider
Defines the standard asynchronous interface for all LLM providers (Gemini, Groq, Mocks).
"""
from abc import ABC, abstractmethod
from typing import Any, AsyncGenerator, Dict, Optional, Tuple

class BaseAIProvider(ABC):
    """
    Abstract AI Provider Interface.
    Enforces contract decoupling so the rest of the application remains vendor-agnostic.
    """

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key or ""
        self.model = model or ""
        self.last_usage: Optional[Dict[str, int]] = None

    @property
    @abstractmethod
    def name(self) -> str:
        """Vendor identifier, e.g. 'gemini' or 'groq'."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if credentials and prerequisites are configured."""
        pass

    @abstractmethod
    async def stream_explanation(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """
        Asynchronously yield incremental text deltas for an explanation request.
        Updates self.last_usage when metadata becomes available.
        """
        pass

    @abstractmethod
    async def stream_follow_up(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """
        Asynchronously yield incremental text deltas for a follow-up conversational question.
        Updates self.last_usage when metadata becomes available.
        """
        pass

    async def generate_explanation(self, options: Dict[str, Any]) -> Tuple[str, Optional[Dict[str, int]]]:
        """
        Non-streaming helper: Accumulates entire explanation and returns (full_text, usage).
        """
        accumulated = []
        async for delta in self.stream_explanation(options):
            accumulated.append(delta)
        return "".join(accumulated), self.last_usage

    async def generate_follow_up(self, options: Dict[str, Any]) -> Tuple[str, Optional[Dict[str, int]]]:
        """
        Non-streaming helper: Accumulates entire follow-up response and returns (full_text, usage).
        """
        accumulated = []
        async for delta in self.stream_follow_up(options):
            accumulated.append(delta)
        return "".join(accumulated), self.last_usage

    def normalize_error(self, err: Exception) -> Dict[str, Any]:
        """Map exception to standard Curio error payload."""
        from apps.ai_engine.services.error_handler import normalize_ai_error
        return normalize_ai_error(err, provider_name=self.name)
