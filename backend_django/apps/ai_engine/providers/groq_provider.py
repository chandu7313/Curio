"""
Curio AI Engine — Groq Provider (Official groq SDK)

Implements real-time asynchronous streaming via Groq's official Python package
using AsyncGroq chat completions.
"""
import logging
from typing import Any, AsyncGenerator, Dict, List, Optional
from django.conf import settings
from groq import AsyncGroq

from apps.ai_engine.providers.base_provider import BaseAIProvider
from apps.ai_engine.services.prompt_builder import (
    build_system_prompt,
    build_user_prompt,
    build_follow_up_user_prompt,
)

logger = logging.getLogger('apps.ai_engine.groq')

class GroqProvider(BaseAIProvider):
    """
    Asynchronous Groq Provider using the official groq Python SDK (AsyncGroq).
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        max_output_tokens: Optional[int] = None,
        temperature: float = 0.3,
        timeout: Optional[float] = None,
    ):
        configured_key = api_key if api_key is not None else getattr(settings, 'GROQ_API_KEY', '')
        configured_model = model or getattr(settings, 'GROQ_MODEL', 'openai/gpt-oss-120b')
        super().__init__(api_key=configured_key, model=configured_model)

        self.max_output_tokens = max_output_tokens or getattr(settings, 'MAX_OUTPUT_TOKENS', 2048)
        self.temperature = temperature
        self.timeout = timeout or getattr(settings, 'AI_REQUEST_TIMEOUT', 30.0)
        self._client: Optional[AsyncGroq] = None

    @property
    def name(self) -> str:
        return 'groq'

    def is_available(self) -> bool:
        return bool(
            self.api_key
            and isinstance(self.api_key, str)
            and self.api_key.strip()
            and self.api_key != 'your_groq_api_key_here'
        )

    def _get_client(self) -> AsyncGroq:
        if not self._client:
            if not self.is_available():
                raise ValueError("Groq API key is not configured.")
            self._client = AsyncGroq(api_key=self.api_key, timeout=self.timeout)
        return self._client

    async def stream_explanation(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """
        Asynchronously stream an explanation from Groq using AsyncGroq chat completions.
        """
        self.last_usage = None
        client = self._get_client()

        active_model = options.get('model') or self.model
        system_prompt = build_system_prompt(options)
        user_prompt = build_user_prompt(options)

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        try:
            response_stream = await client.chat.completions.create(
                model=active_model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_output_tokens,
                stream=True,
            )

            async for chunk in response_stream:
                # Capture usage if present
                usage = getattr(chunk, 'usage', None)
                if usage:
                    self.last_usage = {
                        "inputTokens": getattr(usage, 'prompt_tokens', 0) or 0,
                        "outputTokens": getattr(usage, 'completion_tokens', 0) or 0,
                        "totalTokens": getattr(usage, 'total_tokens', 0) or 0,
                    }

                choices = getattr(chunk, 'choices', []) or []
                for choice in choices:
                    delta = getattr(choice.delta, 'content', None)
                    if delta:
                        yield delta

        except Exception as exc:
            logger.error("Groq explanation stream error: %s", exc)
            raise

    async def stream_follow_up(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """
        Asynchronously stream a follow-up answer from Groq with bounded conversation history.
        """
        self.last_usage = None
        client = self._get_client()

        active_model = options.get('model') or self.model
        system_prompt = build_system_prompt(options)
        user_prompt = build_follow_up_user_prompt(options)

        messages: List[Dict[str, str]] = [
            {"role": "system", "content": system_prompt}
        ]

        # Bounded conversation history (last 6 turns)
        raw_history: List[Dict[str, str]] = (options.get('conversationHistory') or [])[-6:]
        for msg in raw_history:
            content = (msg.get('content') or '').strip()
            if not content:
                continue
            role = 'assistant' if msg.get('role') in ('assistant', 'model') else 'user'
            messages.append({"role": role, "content": content})

        messages.append({"role": "user", "content": user_prompt})

        try:
            response_stream = await client.chat.completions.create(
                model=active_model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_output_tokens,
                stream=True,
            )

            async for chunk in response_stream:
                usage = getattr(chunk, 'usage', None)
                if usage:
                    self.last_usage = {
                        "inputTokens": getattr(usage, 'prompt_tokens', 0) or 0,
                        "outputTokens": getattr(usage, 'completion_tokens', 0) or 0,
                        "totalTokens": getattr(usage, 'total_tokens', 0) or 0,
                    }

                choices = getattr(chunk, 'choices', []) or []
                for choice in choices:
                    delta = getattr(choice.delta, 'content', None)
                    if delta:
                        yield delta

        except Exception as exc:
            logger.error("Groq follow-up stream error: %s", exc)
            raise

