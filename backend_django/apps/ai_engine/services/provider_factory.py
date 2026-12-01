"""
Curio AI Engine — AI Provider Factory

Implements the Provider Pattern to decouple explanation logic from
specific model vendors. Allows dynamic switching between Gemini, Groq,
and test mock providers.
"""
import logging
from typing import Dict, List, Optional
from django.conf import settings

from apps.ai_engine.providers.base_provider import BaseAIProvider
from apps.ai_engine.providers.gemini_provider import GeminiProvider
from apps.ai_engine.providers.groq_provider import GroqProvider

logger = logging.getLogger('apps.ai_engine.factory')

class AIProviderFactory:
    """
    Registry and lifecycle manager for AI providers.
    """

    def __init__(self):
        self._providers: Dict[str, BaseAIProvider] = {}
        self.register_builtin_providers()

    def register_builtin_providers(self) -> None:
        """Register default built-in providers from settings."""
        self.register_provider('gemini', GeminiProvider())
        self.register_provider('groq', GroqProvider())

    def register_provider(self, name: str, provider_instance: BaseAIProvider) -> None:
        """Register a provider instance (useful for custom or mock providers)."""
        if not name or not provider_instance:
            raise ValueError("Provider name and instance are required.")
        self._providers[name.lower().strip()] = provider_instance

    def unregister_provider(self, name: str) -> None:
        """Unregister a provider by name."""
        if name:
            self._providers.pop(name.lower().strip(), None)

    def reset_providers(self) -> None:
        """Reset providers back to default built-ins."""
        self._providers.clear()
        self.register_builtin_providers()

    def get_provider(self, name: Optional[str] = None) -> BaseAIProvider:
        """
        Retrieve a provider by name or return the configured default.
        """
        target_name = (name or getattr(settings, 'DEFAULT_AI_PROVIDER', 'gemini')).lower().strip()
        provider = self._providers.get(target_name)

        if provider:
            return provider

        # Fallback to configured default
        default_name = getattr(settings, 'DEFAULT_AI_PROVIDER', 'gemini').lower().strip()
        default_provider = self._providers.get(default_name)
        if default_provider:
            return default_provider

        # Last resort: first registered provider
        if self._providers:
            return next(iter(self._providers.values()))

        raise ValueError("No AI providers registered in Curio factory.")

    def is_provider_available(self, name: str) -> bool:
        """Check if a specific provider is configured and available."""
        provider = self._providers.get((name or '').lower().strip())
        return bool(provider and provider.is_available())

    def get_available_providers(self) -> List[str]:
        """Get all registered provider names that currently have active credentials."""
        return [
            name for name, provider in self._providers.items()
            if provider.is_available()
        ]

    def get_fallback_provider(self, failed_provider_name: str) -> Optional[BaseAIProvider]:
        """
        Find an alternative provider if failover is enabled and an alternative has valid credentials.
        """
        if not getattr(settings, 'ENABLE_PROVIDER_FAILOVER', True):
            return None

        failed = (failed_provider_name or '').lower().strip()
        for name, provider in self._providers.items():
            if name != failed and provider.is_available():
                return provider

        return None

# Singleton instance
ai_provider_factory = AIProviderFactory()

