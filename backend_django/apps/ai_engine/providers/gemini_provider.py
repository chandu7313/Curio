"""
Curio AI Engine — Google Gemini Provider (Official google-genai SDK)

Implements real-time asynchronous streaming via the official google-genai SDK
using client.aio.models.generate_content_stream.
"""
import logging
from typing import Any, AsyncGenerator, Dict, List, Optional
from django.conf import settings
from google import genai
from google.genai import types

from apps.ai_engine.providers.base_provider import BaseAIProvider
from apps.ai_engine.services.prompt_builder import (
    build_system_prompt,
    build_user_prompt,
    build_follow_up_user_prompt,
)

logger = logging.getLogger('apps.ai_engine.gemini')

class GeminiProvider(BaseAIProvider):
    """
    Asynchronous Google Gemini Provider using the official google-genai Python SDK.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        max_output_tokens: Optional[int] = None,
        temperature: float = 0.3,
    ):
        configured_key = api_key if api_key is not None else getattr(settings, 'GEMINI_API_KEY', '')
        configured_model = model or getattr(settings, 'GEMINI_MODEL', 'gemini-3.1-flash-lite')
        super().__init__(api_key=configured_key, model=configured_model)

        self.max_output_tokens = max_output_tokens or getattr(settings, 'MAX_OUTPUT_TOKENS', 2048)
        self.temperature = temperature
        self._client: Optional[genai.Client] = None

    @property
    def name(self) -> str:
        return 'gemini'

    def is_available(self) -> bool:
        return bool(
            self.api_key
            and isinstance(self.api_key, str)
            and self.api_key.strip()
            and self.api_key != 'your_gemini_api_key_here'
        )

    def _get_client(self) -> genai.Client:
        if not self._client:
            if not self.is_available():
                raise ValueError("Google Gemini API key is not configured.")
            self._client = genai.Client(api_key=self.api_key)
        return self._client

    async def stream_explanation(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """
        Asynchronously stream an explanation from Google Gemini using client.aio.
        """
        self.last_usage = None
        client = self._get_client()

        active_model = options.get('model') or self.model
        system_prompt = build_system_prompt(options)
        user_prompt = build_user_prompt(options)

        try:
            config = types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=self.temperature,
                max_output_tokens=min(self.max_output_tokens, 1024),
                thinking_config=types.ThinkingConfig(thinking_budget=0),
            )
        except Exception:
            config = types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=self.temperature,
                max_output_tokens=min(self.max_output_tokens, 1024),
            )

        try:
            response_stream = await client.aio.models.generate_content_stream(
                model=active_model,
                contents=user_prompt,
                config=config,
            )

            async for chunk in response_stream:
                # Capture usage metadata if provided
                if chunk.usage_metadata:
                    self.last_usage = {
                        "inputTokens": chunk.usage_metadata.prompt_token_count or 0,
                        "outputTokens": chunk.usage_metadata.candidates_token_count or 0,
                        "totalTokens": chunk.usage_metadata.total_token_count or 0,
                    }

                # Extract text
                if chunk.text:
                    yield chunk.text

        except Exception as exc:
            logger.error("Gemini explanation stream error: %s", exc)
            raise

    async def stream_follow_up(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """
        Asynchronously stream a follow-up answer from Google Gemini using client.aio.
        """
        self.last_usage = None
        client = self._get_client()

        active_model = options.get('model') or self.model
        system_prompt = build_system_prompt(options)
        user_prompt = build_follow_up_user_prompt(options)

        # Assemble conversation history into alternating Content turns
        raw_history: List[Dict[str, str]] = (options.get('conversationHistory') or [])[-6:]
        valid_history: List[types.Content] = []

        for msg in raw_history:
            content_text = (msg.get('content') or '').strip()
            if not content_text:
                continue

            role = 'model' if msg.get('role') in ('assistant', 'model') else 'user'

            if not valid_history and role == 'model':
                # First turn must be user
                valid_history.append(
                    types.Content(
                        role='user',
                        parts=[types.Part.from_text(text=f"Original topic: {options.get('selectedText', '')}")],
                    )
                )

            if valid_history and valid_history[-1].role == role:
                # Merge consecutive turns of the same role
                existing_text = valid_history[-1].parts[0].text or ""
                valid_history[-1] = types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=f"{existing_text}\n\n{content_text}")],
                )
            else:
                valid_history.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=content_text)],
                    )
                )

        # Append current user prompt ensuring alternating turns
        if valid_history and valid_history[-1].role == 'user':
            existing_text = valid_history[-1].parts[0].text or ""
            valid_history[-1] = types.Content(
                role='user',
                parts=[types.Part.from_text(text=f"{existing_text}\n\n{user_prompt}")],
            )
        else:
            valid_history.append(
                types.Content(
                    role='user',
                    parts=[types.Part.from_text(text=user_prompt)],
                )
            )

        try:
            config = types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=self.temperature,
                max_output_tokens=min(self.max_output_tokens, 1024),
                thinking_config=types.ThinkingConfig(thinking_budget=0),
            )
        except Exception:
            config = types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=self.temperature,
                max_output_tokens=min(self.max_output_tokens, 1024),
            )

        try:
            response_stream = await client.aio.models.generate_content_stream(
                model=active_model,
                contents=valid_history,
                config=config,
            )

            async for chunk in response_stream:
                if chunk.usage_metadata:
                    self.last_usage = {
                        "inputTokens": chunk.usage_metadata.prompt_token_count or 0,
                        "outputTokens": chunk.usage_metadata.candidates_token_count or 0,
                        "totalTokens": chunk.usage_metadata.total_token_count or 0,
                    }

                if chunk.text:
                    yield chunk.text

        except Exception as exc:
            logger.error("Gemini follow-up stream error: %s", exc)
            raise

