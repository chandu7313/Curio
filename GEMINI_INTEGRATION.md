# Curio — Google Gemini AI Integration Specification

**SDK:** `google-genai` (Official Google Gen AI Python SDK, version 3.0.0+)  
**Implementation File:** [`backend_django/apps/ai_engine/providers/gemini_provider.py`](file:///Volumes/My%20Files/Projects/Curio/backend_django/apps/ai_engine/providers/gemini_provider.py)  
**Default Model:** `gemini-3.5-flash`  

---

## 1. Overview & SDK Selection

Curio integrates with Google Gemini using the **next-generation official `google-genai` Python SDK**, completely replacing the deprecated legacy `google-generativeai` package.

### Key Advantages:
- **Unified Async Client (`client.aio`):** Native coroutines running on Python's asyncio event loop without blocking threads.
- **Strong Typing (`google.genai.types`):** Validated request and response schemas via Pydantic models.
- **Accurate Token Metrics:** Real-time token counts extracted directly from `usage_metadata` on streaming response chunks.

---

## 2. Configuration & Environment Variables

```ini
# Google Gemini Configuration
GEMINI_API_KEY=YourGeminiApiKeyHere
GEMINI_MODEL=gemini-3.5-flash
MAX_OUTPUT_TOKENS=2048
AI_REQUEST_TIMEOUT=30.0
```

Credentials are read dynamically through Django settings (`settings.GEMINI_API_KEY`, `settings.GEMINI_MODEL`).

---

## 3. Asynchronous Streaming Architecture

### Explanation Stream (`stream_explanation`)
```python
from google import genai
from google.genai import types

client = genai.Client(api_key=self.api_key)

config = types.GenerateContentConfig(
    system_instruction=build_system_prompt(options),
    temperature=0.3,
    max_output_tokens=2048,
)

response_stream = await client.aio.models.generate_content_stream(
    model="gemini-3.5-flash",
    contents=build_user_prompt(options),
    config=config,
)

async for chunk in response_stream:
    if chunk.usage_metadata:
        self.last_usage = {
            "inputTokens": chunk.usage_metadata.prompt_token_count,
            "outputTokens": chunk.usage_metadata.candidates_token_count,
            "totalTokens": chunk.usage_metadata.total_token_count,
        }
    if chunk.text:
        yield chunk.text
```

### Multi-turn Follow-up Stream (`stream_follow_up`)
In conversational Q&A, the Gemini API enforces strict alternating dialogue turns (`user` ↔ `model`):

1. **Role Mapping:** Incoming `assistant` roles are mapped to `model`; `user` roles remain `user`.
2. **First Turn Anchor:** If the first message is an assistant response, a synthetic user topic anchor (`Original topic: <term>`) is prepended.
3. **Turn Merging:** Consecutive turns with the same role are automatically merged into a single multi-part turn to satisfy Gemini API constraints.
4. **Final User Query:** The active user question is appended as the terminating `user` turn.

```python
valid_history.append(
    types.Content(
        role="user",
        parts=[types.Part.from_text(text=user_prompt)],
    )
)
```

---

## 4. Usage Metadata & Token Extraction

Unlike REST-polling architectures, token usage is delivered directly on the streaming chunks:
```python
if chunk.usage_metadata:
    usage = {
        "inputTokens": chunk.usage_metadata.prompt_token_count or 0,
        "outputTokens": chunk.usage_metadata.candidates_token_count or 0,
        "totalTokens": chunk.usage_metadata.total_token_count or 0,
    }
```
This metadata is encapsulated into the final SSE `done` event dispatched to the Chrome Extension.

---

## 5. Error Normalization Matrix

| Upstream Gemini Exception / Condition | Mapped Curio Code | Retryable | User-Facing Action |
| :--- | :--- | :---: | :--- |
| `API_KEY_INVALID`, 401, 403 | `AUTHENTICATION_ERROR` | `False` | Prompt user to verify API key in settings |
| `RESOURCE_EXHAUSTED`, 429, Quota | `RATE_LIMITED` | `True` | Transient pause; client can retry |
| `INVALID_ARGUMENT`, 400 | `INVALID_REQUEST` | `False` | Request payload rejected |
| `UNAVAILABLE`, 503, Overloaded | `PROVIDER_UNAVAILABLE` | `True` | Triggers pre-stream failover to Groq |
| `asyncio.CancelledError`, Disconnect | `CANCELLED` | `False` | Stream cleanly aborted by client |

