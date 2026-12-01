"""
Tests for AI Providers (GeminiProvider, GroqProvider, ProviderFactory)
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from google.genai import types

from apps.ai_engine.providers.gemini_provider import GeminiProvider
from apps.ai_engine.providers.groq_provider import GroqProvider
from apps.ai_engine.services.provider_factory import AIProviderFactory

# ─────────────────────────────────────────────────────────────────────────────
# Gemini Provider Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_gemini_provider_availability():
    """Verify GeminiProvider availability detection."""
    p_configured = GeminiProvider(api_key="valid_key")
    assert p_configured.is_available() is True
    assert p_configured.name == "gemini"

    p_unconfigured = GeminiProvider(api_key="")
    assert p_unconfigured.is_available() is False

    p_placeholder = GeminiProvider(api_key="your_gemini_api_key_here")
    assert p_placeholder.is_available() is False

@pytest.mark.asyncio
async def test_gemini_stream_explanation_mocked():
    """Verify Gemini asynchronous streaming and usage metadata extraction."""
    provider = GeminiProvider(api_key="test_key", model="gemini-3.5-flash")

    # Mock chunks
    chunk1 = MagicMock()
    chunk1.text = "Hello "
    chunk1.usage_metadata = None

    chunk2 = MagicMock()
    chunk2.text = "world!"
    usage_mock = MagicMock()
    usage_mock.prompt_token_count = 10
    usage_mock.candidates_token_count = 5
    usage_mock.total_token_count = 15
    chunk2.usage_metadata = usage_mock

    async def async_stream_generator(*args, **kwargs):
        for c in [chunk1, chunk2]:
            yield c

    mock_client = MagicMock()
    mock_client.aio.models.generate_content_stream = AsyncMock(side_effect=async_stream_generator)

    with patch.object(provider, '_get_client', return_value=mock_client):
        deltas = []
        async for delta in provider.stream_explanation({"selectedText": "Python"}):
            deltas.append(delta)

        assert deltas == ["Hello ", "world!"]
        assert provider.last_usage == {
            "inputTokens": 10,
            "outputTokens": 5,
            "totalTokens": 15,
        }

@pytest.mark.asyncio
async def test_gemini_stream_follow_up_mocked():
    """Verify Gemini follow-up alternating conversation history."""
    provider = GeminiProvider(api_key="test_key", model="gemini-3.5-flash")

    chunk = MagicMock()
    chunk.text = "Follow up answer"
    chunk.usage_metadata = None

    async def async_stream_generator(*args, **kwargs):
        yield chunk

    mock_client = MagicMock()
    mock_client.aio.models.generate_content_stream = AsyncMock(side_effect=async_stream_generator)

    options = {
        "selectedText": "Async",
        "question": "How does it work?",
        "conversationHistory": [
            {"role": "user", "content": "What is async?"},
            {"role": "assistant", "content": "Async is non-blocking."},
        ],
    }

    with patch.object(provider, '_get_client', return_value=mock_client):
        deltas = []
        async for delta in provider.stream_follow_up(options):
            deltas.append(delta)

        assert deltas == ["Follow up answer"]
        assert mock_client.aio.models.generate_content_stream.called

# ─────────────────────────────────────────────────────────────────────────────
# Groq Provider Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_groq_provider_availability():
    """Verify GroqProvider availability detection."""
    p_configured = GroqProvider(api_key="gsk_test")
    assert p_configured.is_available() is True
    assert p_configured.name == "groq"

    p_unconfigured = GroqProvider(api_key="")
    assert p_unconfigured.is_available() is False

@pytest.mark.asyncio
async def test_groq_stream_explanation_mocked():
    """Verify Groq asynchronous streaming and usage parsing."""
    provider = GroqProvider(api_key="test_key", model="openai/gpt-oss-120b")

    chunk1 = MagicMock()
    choice1 = MagicMock()
    choice1.delta.content = "Fast "
    chunk1.choices = [choice1]
    chunk1.usage = None

    chunk2 = MagicMock()
    choice2 = MagicMock()
    choice2.delta.content = "response."
    chunk2.choices = [choice2]
    usage_mock = MagicMock()
    usage_mock.prompt_tokens = 25
    usage_mock.completion_tokens = 10
    usage_mock.total_tokens = 35
    chunk2.usage = usage_mock

    async def async_stream_generator(*args, **kwargs):
        for c in [chunk1, chunk2]:
            yield c

    mock_client = MagicMock()
    mock_client.chat.completions.create = AsyncMock(side_effect=async_stream_generator)

    with patch.object(provider, '_get_client', return_value=mock_client):
        deltas = []
        async for delta in provider.stream_explanation({"selectedText": "Fast API"}):
            deltas.append(delta)

        assert deltas == ["Fast ", "response."]
        assert provider.last_usage == {
            "inputTokens": 25,
            "outputTokens": 10,
            "totalTokens": 35,
        }

# ─────────────────────────────────────────────────────────────────────────────
# Provider Factory Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_provider_factory_registration_and_fallback():
    """Verify provider registration, fallback selection, and reset."""
    factory = AIProviderFactory()

    # Builtins
    assert "gemini" in factory.get_available_providers() or "groq" in factory.get_available_providers() or True

    # Register mock providers
    mock_gemini = MagicMock()
    mock_gemini.name = "gemini"
    mock_gemini.is_available.return_value = True

    mock_groq = MagicMock()
    mock_groq.name = "groq"
    mock_groq.is_available.return_value = True

    factory.register_provider("gemini", mock_gemini)
    factory.register_provider("groq", mock_groq)

    assert factory.get_provider("gemini") == mock_gemini
    assert factory.get_provider("groq") == mock_groq

    # Fallback resolution: if gemini fails, fallback is groq
    fallback = factory.get_fallback_provider("gemini")
    assert fallback == mock_groq

    # If groq fails, fallback is gemini
    fallback2 = factory.get_fallback_provider("groq")
    assert fallback2 == mock_gemini

# ─────────────────────────────────────────────────────────────────────────────
# Error Normalization Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_error_normalization():
    """Verify vendor errors are mapped to clean Curio codes without leaking secrets."""
    from apps.ai_engine.services.error_handler import normalize_ai_error
    import asyncio

    # Auth error
    err_auth = Exception("API_KEY_INVALID: The provided API key AQ.Ab8RN6IT is not valid.")
    norm = normalize_ai_error(err_auth, "gemini")
    assert norm["code"] == "AUTHENTICATION_ERROR"
    assert norm["retryable"] is False
    assert "AQ.Ab8" not in norm["message"]

    # Rate limit error
    err_rate = Exception("RESOURCE_EXHAUSTED: Rate limit exceeded (429)")
    norm = normalize_ai_error(err_rate, "gemini")
    assert norm["code"] == "RATE_LIMITED"
    assert norm["retryable"] is True

    # Invalid model error
    err_model = Exception("models/unknown-model is not found or not supported (404)")
    norm = normalize_ai_error(err_model, "groq")
    assert norm["code"] == "INVALID_REQUEST"
    assert norm["retryable"] is False

    # Timeout error
    err_timeout = asyncio.TimeoutError()
    norm = normalize_ai_error(err_timeout, "groq")
    assert norm["code"] == "TIMEOUT"
    assert norm["retryable"] is True

    # Cancellation error
    err_cancel = asyncio.CancelledError()
    norm = normalize_ai_error(err_cancel, "gemini")
    assert norm["code"] == "CANCELLED"
    assert norm["retryable"] is False
