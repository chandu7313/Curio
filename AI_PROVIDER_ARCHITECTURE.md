# Curio — AI Provider Architecture (Python / Django)

**Document Version:** 1.0.0  
**Target:** Curio Backend AI Engine (`apps/ai_engine/`)  
**Technology Stack:** Python 3.12+ | Django 6.1.3 | ASGI (Uvicorn) | google-genai 3.0.0 | groq 1.7.0  

---

## 1. Architectural Overview & Design Philosophy

The Curio AI Engine is built on the **Provider Pattern**, fully decoupling high-level learning intelligence and explanation orchestration from specific LLM vendors.

```mermaid
graph TD
    Client["Chrome Extension MV3 / Web Page"] -->|POST /api/v1/explain/stream (SSE)| View["apps.ai_engine.views.ExplainStreamView"]
    Client -->|POST /api/v1/explain/follow-up/stream (SSE)| FUView["apps.ai_engine.views.FollowUpStreamView"]

    View --> Serializer["serializers.ExplainStreamSerializer"]
    FUView --> FUSerializer["serializers.FollowUpStreamSerializer"]

    Serializer --> Orchestrator["services.ExplanationService"]
    FUSerializer --> Orchestrator

    Orchestrator --> Factory["services.AIProviderFactory"]
    Factory -->|Resolves Active & Fallback| Base["providers.BaseAIProvider"]

    Base --> Gemini["providers.GeminiProvider (google-genai)"]
    Base --> Groq["providers.GroqProvider (groq.AsyncGroq)"]

    Orchestrator --> Prompt["services.PromptBuilder (XML Injection Fences)"]
    Orchestrator --> SSE["services.StreamingService (W3C Wire Protocol)"]
    Orchestrator --> Error["services.ErrorHandler (Safe Normalization)"]
```

### Core Design Principles:
1. **Asynchronous Non-Blocking Execution (ASGI):** Every provider operation executes natively as an `async for delta in ...` asynchronous generator. The server uses Django's `StreamingHttpResponse` over ASGI (Uvicorn) so concurrent users never block worker threads.
2. **Strict Wire-Protocol Compatibility:** The frontend extension cannot distinguish whether a response originates from Gemini, Groq, or the legacy Express backend. SSE event names (`start`, `delta`, `done`, `error`) and JSON payloads match byte-for-byte.
3. **Pre-Stream Failover Guarantee:** If the primary configured provider fails before emitting any token (`delta_count == 0`), the orchestrator seamlessly attempts failover to the secondary configured provider. Once streaming starts (`delta_count > 0`), failover is strictly forbidden to prevent corrupted, disjointed outputs.
4. **Prompt Injection Boundary:** All user-selected webpage content is strictly encapsulated within XML data delimiters (`<untrusted_webpage_content>`, `<user_selected_text>`) to prevent prompt injection attacks.
5. **Zero Credential Exposure:** API keys (`GEMINI_API_KEY`, `GROQ_API_KEY`) reside exclusively in backend environment variables and are never transmitted to the browser or logged.

---

## 2. Component Hierarchy & File Structure

```
backend_django/apps/ai_engine/
├── providers/
│   ├── __init__.py
│   ├── base_provider.py         # Abstract BaseAIProvider contract
│   ├── gemini_provider.py       # Official google-genai async streaming implementation
│   └── groq_provider.py         # Official groq AsyncGroq streaming implementation
├── services/
│   ├── __init__.py
│   ├── provider_factory.py      # Dynamic provider registry & fallback resolver
│   ├── explanation_service.py   # Stream orchestration & pre-stream failover
│   ├── prompt_builder.py        # System instructions, depth modes & XML delimiters
│   ├── streaming_service.py     # SSE wire protocol formatting helpers
│   └── error_handler.py         # Vendor error normalization
├── serializers.py               # DRF request payload validators
├── views.py                     # Native async Django views for ASGI
└── urls.py                      # /stream and /follow-up/stream endpoints
```

---

## 3. Provider Interface (`BaseAIProvider`)

Every LLM provider inherits from `BaseAIProvider`:

```python
class BaseAIProvider(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Vendor identifier, e.g. 'gemini' or 'groq'."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if credentials and configuration are active."""
        pass

    @abstractmethod
    async def stream_explanation(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Yield text deltas for initial explanation."""
        pass

    @abstractmethod
    async def stream_follow_up(self, options: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Yield text deltas for conversational follow-up questions."""
        pass

    def normalize_error(self, err: Exception) -> Dict[str, Any]:
        """Map vendor exception to standardized Curio error dictionary."""
        pass
```

---

## 4. Orchestration & Failover State Machine

```mermaid
stateDiagram-v2
    [*] --> RequestReceived
    RequestReceived --> ValidatePayload
    ValidatePayload --> SelectPrimaryProvider
    SelectPrimaryProvider --> EmitStartEvent

    EmitStartEvent --> StreamDeltas
    StreamDeltas --> EmitDeltaEvent: delta emitted (deltaCount++)
    EmitDeltaEvent --> StreamDeltas

    StreamDeltas --> EmitDoneEvent: stream finished
    EmitDoneEvent --> [*]

    EmitStartEvent --> CheckFailover: Exception (deltaCount == 0)
    CheckFailover --> SelectFallbackProvider: Fallback available
    SelectFallbackProvider --> EmitFallbackStart: Emit start (fallback)
    EmitFallbackStart --> StreamDeltas

    CheckFailover --> EmitErrorEvent: No fallback available
    StreamDeltas --> EmitErrorEvent: Exception (deltaCount > 0)
    EmitErrorEvent --> [*]
```

### Pre-Stream Failover Rules:
1. **Permitted:** When primary provider throws during connection setup, authentication, or before the first token chunk is received (`delta_count == 0`).
2. **Forbidden:** Once `delta_count > 0`. If a provider disconnects midway, an `error` SSE event is emitted immediately. Merging partial outputs from two different LLMs with differing styles, tokenizers, and tones would corrupt the user's reading experience.

---

## 5. Security Architecture

1. **Untrusted Input Isolation:** Webpage content is treated strictly as passive data. The prompt builder isolates all webpage texts inside unambiguous XML tags (`<user_selected_text>`, `<immediate_sentence>`, `<surrounding_context>`).
2. **Model Pinning & Configurable Fallbacks:** Supported models (`gemini-3.5-flash`, `openai/gpt-oss-120b`) are specified via `.env`, allowing instant zero-code upgrades when vendors deprecate model tags.
3. **Safe Error Sanitization:** `ErrorHandler` intercepts all vendor exceptions, stripping internal query strings, secret tokens, and raw stack traces before responding to the client.

