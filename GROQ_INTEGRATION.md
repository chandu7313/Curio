# Curio — Groq AI Integration Specification

**SDK:** `groq` (Official Groq Python SDK, version 1.7.0+)  
**Implementation File:** [`backend_django/apps/ai_engine/providers/groq_provider.py`](file:///Volumes/My%20Files/Projects/Curio/backend_django/apps/ai_engine/providers/groq_provider.py)  
**Default Model:** `openai/gpt-oss-120b` (or `llama-3.3-70b-versatile`)  

---

## 1. Overview & SDK Selection

Curio integrates with Groq for ultra-low latency AI streaming completions using Groq's official **`groq` Python SDK** via `AsyncGroq`.

### Key Advantages:
- **Sub-100ms Time-to-First-Token (TTFT):** LPUs (Language Processing Units) deliver instantaneous response streaming.
- **Native Async Client (`AsyncGroq`):** Non-blocking HTTP/2 connections running over asyncio.
- **OpenAI-Compatible Chat Protocol:** Standard message format (`system`, `user`, `assistant`).

---

## 2. Configuration & Environment Variables

```ini
# Groq Configuration
GROQ_API_KEY=gsk_YourGroqApiKeyHere
GROQ_MODEL=openai/gpt-oss-120b
MAX_OUTPUT_TOKENS=2048
AI_REQUEST_TIMEOUT=30.0
```

---

## 3. Asynchronous Streaming Architecture

### Explanation Stream (`stream_explanation`)
```python
from groq import AsyncGroq

client = AsyncGroq(api_key=self.api_key, timeout=self.timeout)

messages = [
    {"role": "system", "content": build_system_prompt(options)},
    {"role": "user", "content": build_user_prompt(options)},
]

response_stream = await client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=messages,
    temperature=0.3,
    max_tokens=2048,
    stream=True,
)

async for chunk in response_stream:
    if getattr(chunk, 'usage', None):
        self.last_usage = {
            "inputTokens": chunk.usage.prompt_tokens,
            "outputTokens": chunk.usage.completion_tokens,
            "totalTokens": chunk.usage.total_tokens,
        }
    choices = getattr(chunk, 'choices', []) or []
    for choice in choices:
        delta = getattr(choice.delta, 'content', None)
        if delta:
            yield delta
```

### Multi-turn Follow-up Stream (`stream_follow_up`)
Bounded conversation history preserves conversational continuity while guarding against token exhaustion:
- History is pruned to the **last 6 message turns**.
- Each turn maps cleanly to `assistant` or `user`.
- Current follow-up prompt is appended as the final `user` message.

---

## 4. Error Normalization Matrix

| Upstream Groq Exception / Condition | Mapped Curio Code | Retryable | User-Facing Action |
| :--- | :--- | :---: | :--- |
| `AuthenticationError`, 401 | `AUTHENTICATION_ERROR` | `False` | Prompt user to check `GROQ_API_KEY` |
| `RateLimitError`, 429 | `RATE_LIMITED` | `True` | Transient limit; client can retry |
| `BadRequestError`, 400 | `INVALID_REQUEST` | `False` | Malformed parameters or invalid model |
| `APIConnectionError`, 503 | `PROVIDER_UNAVAILABLE` | `True` | Triggers pre-stream failover to Gemini |
| `APITimeoutError` | `TIMEOUT` | `True` | Exceeded `AI_REQUEST_TIMEOUT` |
| `asyncio.CancelledError` | `CANCELLED` | `False` | User closed popup or stopped stream |

