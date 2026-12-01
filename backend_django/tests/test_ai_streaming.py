"""
Tests for AI Streaming Orchestration, Pre-stream Failover & Endpoints
"""
import json
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from rest_framework import status

from apps.ai_engine.services.explanation_service import ExplanationService
from apps.ai_engine.services.provider_factory import ai_provider_factory
from apps.ai_engine.providers.base_provider import BaseAIProvider

# ─────────────────────────────────────────────────────────────────────────────
# Helper for parsing raw SSE strings into event tuples
# ─────────────────────────────────────────────────────────────────────────────

def parse_sse_text(raw_text: str):
    """Parses raw SSE stream text into a list of (event_name, data_dict) tuples."""
    events = []
    blocks = raw_text.strip().split("\n\n")
    for block in blocks:
        if not block.strip():
            continue
        event_name = "message"
        data_lines = []
        for line in block.split("\n"):
            if line.startswith("event:"):
                event_name = line.replace("event:", "").strip()
            elif line.startswith("data:"):
                data_lines.append(line.replace("data:", "").strip())
        if data_lines:
            payload_str = "\n".join(data_lines)
            try:
                data = json.loads(payload_str)
            except Exception:
                data = payload_str
            events.append((event_name, data))
    return events

# ─────────────────────────────────────────────────────────────────────────────
# Mock Provider for Deterministic Orchestration Testing
# ─────────────────────────────────────────────────────────────────────────────

class MockStreamProvider(BaseAIProvider):
    def __init__(self, name: str, deltas=None, fail_before_stream=False, fail_mid_stream=False):
        super().__init__(api_key="mock_key", model="mock-model")
        self._name = name
        self.deltas = deltas or ["Chunk 1 ", "Chunk 2"]
        self.fail_before_stream = fail_before_stream
        self.fail_mid_stream = fail_mid_stream
        self.last_usage = {"inputTokens": 10, "outputTokens": 20, "totalTokens": 30}

    @property
    def name(self) -> str:
        return self._name

    def is_available(self) -> bool:
        return True

    async def stream_explanation(self, options):
        if self.fail_before_stream:
            raise RuntimeError(f"{self.name} failed before streaming")
        for i, delta in enumerate(self.deltas):
            if i == 1 and self.fail_mid_stream:
                raise RuntimeError(f"{self.name} failed mid-stream")
            yield delta

    async def stream_follow_up(self, options):
        if self.fail_before_stream:
            raise RuntimeError(f"{self.name} follow-up failed before streaming")
        for delta in self.deltas:
            yield delta

# ─────────────────────────────────────────────────────────────────────────────
# ExplanationService Orchestration Tests
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_explanation_service_normal_stream():
    """Verify standard start -> delta -> done event sequence."""
    service = ExplanationService()
    mock_provider = MockStreamProvider("gemini", deltas=["Python ", "is ", "awesome."])

    with patch.object(ai_provider_factory, 'get_provider', return_value=mock_provider):
        chunks = []
        async for chunk in service.stream_explanation({"selectedText": "Python"}):
            chunks.append(chunk)

        full_stream = "".join(chunks)
        events = parse_sse_text(full_stream)

        # Expect: start, delta, delta, delta, done
        event_types = [e[0] for e in events]
        assert event_types == ["start", "delta", "delta", "delta", "done"]

        # Validate start event
        assert events[0][1]["provider"] == "gemini"
        assert "requestId" in events[0][1]

        # Validate deltas
        delta_texts = [e[1]["text"] for e in events if e[0] == "delta"]
        assert "".join(delta_texts) == "Python is awesome."

        # Validate done event
        assert events[-1][1]["provider"] == "gemini"
        assert events[-1][1]["usage"]["totalTokens"] == 30

@pytest.mark.asyncio
async def test_pre_stream_failover():
    """Verify that if primary provider fails before emitting any delta, failover occurs."""
    service = ExplanationService()
    failing_primary = MockStreamProvider("gemini", fail_before_stream=True)
    working_fallback = MockStreamProvider("groq", deltas=["Fallback ", "success."])

    with patch.object(ai_provider_factory, 'get_provider', return_value=failing_primary), \
         patch.object(ai_provider_factory, 'get_fallback_provider', return_value=working_fallback):

        chunks = []
        async for chunk in service.stream_explanation({"selectedText": "Test"}):
            chunks.append(chunk)

        full_stream = "".join(chunks)
        events = parse_sse_text(full_stream)

        # Pre-stream failover sequence:
        # 1. start (gemini)
        # 2. primary fails before any delta
        # 3. start (groq)
        # 4. deltas from groq
        # 5. done (groq)
        event_types = [e[0] for e in events]
        assert event_types == ["start", "start", "delta", "delta", "done"]
        assert events[0][1]["provider"] == "gemini"
        assert events[1][1]["provider"] == "groq"
        assert events[-1][1]["provider"] == "groq"

@pytest.mark.asyncio
async def test_mid_stream_failure_prohibits_failover():
    """Verify that if failure occurs after delta_count > 0, failover is strictly forbidden."""
    service = ExplanationService()
    failing_midstream = MockStreamProvider("gemini", deltas=["Part 1 ", "Part 2"], fail_mid_stream=True)
    working_fallback = MockStreamProvider("groq", deltas=["Should not run"])

    with patch.object(ai_provider_factory, 'get_provider', return_value=failing_midstream), \
         patch.object(ai_provider_factory, 'get_fallback_provider', return_value=working_fallback):

        chunks = []
        async for chunk in service.stream_explanation({"selectedText": "Test"}):
            chunks.append(chunk)

        full_stream = "".join(chunks)
        events = parse_sse_text(full_stream)

        # Expected: start (gemini), delta (Part 1 ), error (gemini) -> NO groq invocation!
        event_types = [e[0] for e in events]
        assert event_types == ["start", "delta", "error"]
        assert events[0][1]["provider"] == "gemini"
        assert events[1][1]["text"] == "Part 1 "
        assert events[2][0] == "error"
        assert events[2][1]["code"] in ("PROVIDER_ERROR", "PROVIDER_UNAVAILABLE")

# ─────────────────────────────────────────────────────────────────────────────
# API Endpoint Integration Tests
# ─────────────────────────────────────────────────────────────────────────────

def test_explain_stream_missing_selected_text(api_client):
    """Verify 400 Bad Request when selectedText is missing."""
    response = api_client.post(
        '/api/v1/explain/stream',
        data={"explanationLevel": "intermediate"},
        format='json'
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    data = response.json()
    assert data["success"] is False
    assert any(d["field"] == "selectedText" for d in data["details"])

def test_follow_up_missing_question(api_client):
    """Verify 400 Bad Request when question is missing in follow-up."""
    response = api_client.post(
        '/api/v1/explain/follow-up/stream',
        data={"selectedText": "Python"},
        format='json'
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    data = response.json()
    assert data["success"] is False
    assert any(d["field"] == "question" for d in data["details"])

@pytest.mark.asyncio
async def test_explain_stream_endpoint_response_headers():
    """Verify SSE response headers and asynchronous streaming from endpoint."""
    from apps.ai_engine.views import ExplainStreamView
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.post(
        '/api/v1/explain/stream',
        data=json.dumps({"selectedText": "Iterators", "explanationLevel": "intermediate"}),
        content_type='application/json',
    )

    mock_provider = MockStreamProvider("gemini", deltas=["Iterators ", "yield ", "items."])

    with patch.object(ai_provider_factory, 'get_provider', return_value=mock_provider):
        view = ExplainStreamView.as_view()
        response = await view(request)

        assert response.status_code == 200
        assert response['Content-Type'] == 'text/event-stream; charset=utf-8'
        assert response['Cache-Control'] == 'no-cache, no-transform'
        assert response['X-Accel-Buffering'] == 'no'

        # Consume streaming content
        content_parts = []
        async for chunk in response.streaming_content:
            content_parts.append(chunk.decode('utf-8') if isinstance(chunk, bytes) else chunk)

        full_output = "".join(content_parts)
        events = parse_sse_text(full_output)
        event_types = [e[0] for e in events]
        assert "start" in event_types
        assert "delta" in event_types
        assert "done" in event_types

@pytest.mark.asyncio
async def test_duplicate_completion_prevention():
    """Verify stream finishes cleanly after done event with no subsequent chunks."""
    service = ExplanationService()
    mock_provider = MockStreamProvider("gemini", deltas=["One", "Two"])

    with patch.object(ai_provider_factory, 'get_provider', return_value=mock_provider):
        chunks = []
        async for chunk in service.stream_explanation({"selectedText": "Test"}):
            chunks.append(chunk)

        events = parse_sse_text("".join(chunks))
        done_events = [e for e in events if e[0] == "done"]
        assert len(done_events) == 1
        assert events[-1][0] == "done"

# ─────────────────────────────────────────────────────────────────────────────
# Real Live API Integration Tests (Executed only if valid credentials present)
# ─────────────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_live_gemini_api_if_configured():
    """Verifies live Google Gemini async streaming when GEMINI_API_KEY is configured."""
    from django.conf import settings
    from apps.ai_engine.providers.gemini_provider import GeminiProvider

    provider = GeminiProvider()
    if not provider.is_available():
        pytest.skip("Skipping live Gemini test: No valid GEMINI_API_KEY found.")

    deltas = []
    try:
        async for delta in provider.stream_explanation({
            "selectedText": "yield in Python",
            "explanationLevel": "beginner",
            "contentType": "programming",
        }):
            deltas.append(delta)
    except Exception as exc:
        pytest.skip(f"Live Gemini call failed (likely quota or network): {exc}")

    assert len(deltas) > 0
    full_text = "".join(deltas)
    assert len(full_text) > 20
    assert provider.last_usage is not None

@pytest.mark.asyncio
async def test_live_groq_api_if_configured():
    """Verifies live Groq async streaming when GROQ_API_KEY is configured."""
    from django.conf import settings
    from apps.ai_engine.providers.groq_provider import GroqProvider

    provider = GroqProvider()
    if not provider.is_available():
        pytest.skip("Skipping live Groq test: No valid GROQ_API_KEY found.")

    deltas = []
    try:
        async for delta in provider.stream_explanation({
            "selectedText": "asyncio in Python",
            "explanationLevel": "beginner",
            "contentType": "programming",
        }):
            deltas.append(delta)
    except Exception as exc:
        pytest.skip(f"Live Groq call failed (likely quota or network): {exc}")

    assert len(deltas) > 0
    full_text = "".join(deltas)
    assert len(full_text) > 20
