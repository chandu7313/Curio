# CURIO — DJANGO TARGET ARCHITECTURE DESIGN SPECIFICATION

**Document Version:** 1.0.0  
**Author:** Principal Software Architect  
**Target:** Curio Backend (Python / Django 6.1.3 + DRF 3.18.3)  
**Date:** November 2026  

---

## 1. Architectural Blueprint & Philosophy

The objective of the Django migration is to replace the Node.js Express backend with a resilient, scalable, and idiomatic Python service while guaranteeing **100% compatibility** with the existing Chrome Extension frontend.

```mermaid
graph TD
    ChromeExt["Chrome Extension MV3 (React / Tailwind)"] -->|HTTP POST /api/v1/explain/stream (SSE)| Uvicorn["ASGI Server (Uvicorn)"]
    ChromeExt -->|GET /api/v1/health| Uvicorn
    ChromeExt -->|POST /api/v1/sync| Uvicorn

    subgraph Django_Backend ["Curio Django Backend (ASGI Mode)"]
        Uvicorn --> ASGI["curio_project.asgi:application"]
        ASGI --> PNAMiddleware["PNA & CORS Middleware"]
        PNAMiddleware --> SecurityMiddleware["Security & Throttling Middleware"]
        SecurityMiddleware --> URLRouter["URL Router (urls.py)"]

        URLRouter --> HealthView["core.views.HealthCheckView"]
        URLRouter --> ExplainStreamView["ai_engine.views.ExplainStreamView"]
        URLRouter --> FollowUpStreamView["ai_engine.views.FollowUpStreamView"]
        URLRouter --> KnowledgeViews["knowledge.views.Sync / Concepts / Purge"]

        ExplainStreamView --> Orchestrator["ai_engine.services.AIOrchestrator"]
        FollowUpStreamView --> Orchestrator

        Orchestrator --> GeminiClient["google-genai Python SDK (Async)"]
        Orchestrator --> GroqClient["groq Python SDK (AsyncGroq)"]

        KnowledgeViews --> DjangoORM["Django ORM (psycopg 3)"]
    end

    DjangoORM --> PostgreSQL[("PostgreSQL 16 (curio-postgres)")]
    GeminiClient --> GoogleAPI["Google Generative Language API"]
    GroqClient --> GroqAPI["Groq Cloud API"]
```

### Core Architecture Pillars:
1. **Asynchronous Streaming First (ASGI):** The backend executes strictly in **ASGI mode** using **Uvicorn**. Synchronous WSGI workers are fundamentally unsuited for long-lived Server-Sent Events (SSE), as each concurrent streaming explanation would block a worker thread. Django 6 async view handlers combined with async generators yield streaming chunks with zero thread blocking.
2. **Sibling Directory Isolation:** The Django codebase resides in a dedicated directory (`backend_django/`) inside the Curio repository, completely independent of `backend/` (Node.js). The Node.js service remains functional and untouched.
3. **Official Python SDK Adoption:**
   - **Google Gen AI:** Official `google-genai` SDK using `client.aio.models.generate_content_stream`.
   - **Groq:** Official `groq` SDK using `AsyncGroq(api_key=...).chat.completions.create(stream=True)`.
4. **Zero Frontend Modifications:** The exact URL routes, request schemas, SSE event names (`start`, `delta`, `done`, `error`), and response headers are reproduced identically.

---

## 2. Directory & Application Layout

The Django project will be structured under `backend_django/`:

```
Curio/
├── backend/                       # Untouched legacy Node.js Express backend
├── backend_django/                # NEW Python Django Backend
│   ├── manage.py                  # Django CLI entrypoint
│   ├── pyproject.toml             # Modern Python project dependencies & metadata
│   ├── requirements.txt           # Pinned production requirements
│   ├── requirements-dev.txt       # Development & testing dependencies
│   ├── Dockerfile                 # Multi-stage production Python Dockerfile
│   ├── .env.example               # Template environment configuration
│   │
│   ├── curio_project/             # Project Configuration Root
│   │   ├── __init__.py
│   │   ├── settings.py            # Django 6 configuration (environ-based)
│   │   ├── urls.py                # Root URL dispatcher
│   │   ├── asgi.py                # ASGI application definition (Uvicorn entrypoint)
│   │   └── wsgi.py                # Standard WSGI fallback
│   │
│   ├── apps/
│   │   ├── core/                  # Core Utilities & System Health
│   │   │   ├── middleware/        # PNA, CORS, and Security middleware
│   │   │   │   ├── pna.py         # Private Network Access header injector
│   │   │   │   └── logging.py     # Structured JSON request logging
│   │   │   ├── views.py           # /health and /api/v1/health endpoints
│   │   │   ├── exceptions.py      # Standardized DRF exception handlers
│   │   │   └── utils/             # SSE formatter, crypto, time helpers
│   │   │       └── sse.py         # SSE chunk formatter & generator wrappers
│   │   │
│   │   ├── ai_engine/             # AI Explanation & Streaming System
│   │   │   ├── serializers.py     # Request validation (ExplainStream, FollowUpStream)
│   │   │   ├── views.py           # Async Streaming Views (StreamingHttpResponse)
│   │   │   ├── prompt_builder.py  # Prompt injection fences & depth prompt construction
│   │   │   ├── services/          # Provider abstractions & orchestration
│   │   │   │   ├── orchestrator.py# Failover coordinator & lifecycle manager
│   │   │   │   ├── base.py        # Abstract AI Provider Base Class
│   │   │   │   ├── gemini.py      # Google Gen AI Python SDK async streaming
│   │   │   │   └── groq.py        # Groq Python SDK async streaming
│   │   │
│   │   └── knowledge/             # Knowledge Vault & Learning Intelligence
│   │       ├── models.py          # PostgreSQL ORM models (matching schema.sql)
│   │       ├── serializers.py     # Sync, Concept, Explanation DRF serializers
│   │       ├── views.py           # Sync, Retrieval, GDPR Purge views
│   │       ├── knowledge_graph.py # Static curated knowledge graph & alias normalizers
│   │       └── analyzer.py        # Dynamic relationship engine (LLM + graph fallback)
│   │
│   └── tests/                     # Automated Test Suite
│       ├── conftest.py            # Pytest fixtures & async event loops
│       ├── test_health.py         # Health endpoint contract tests
│       ├── test_ai_streaming.py   # SSE streaming & failover tests
│       ├── test_knowledge_sync.py # Batch sync & upsert tests
│       └── test_contracts.py      # Parity tests against CURRENT_API_CONTRACTS.md
```

---

## 3. Asynchronous Streaming Architecture (SSE over ASGI)

### 3.1 Streaming View Implementation Blueprint
In Django 6, an asynchronous view returning a `StreamingHttpResponse` wrapping an asynchronous generator handles continuous SSE streaming without blocking worker threads:

```python
# apps/ai_engine/views.py
import json
from django.http import StreamingHttpResponse
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from .serializers import ExplainStreamSerializer
from .services.orchestrator import AIOrchestrator

class ExplainStreamView(APIView):
    """
    Asynchronous Server-Sent Events (SSE) explanation streaming endpoint.
    Path: /api/v1/explain/stream
    """
    authentication_classes = []  # Public endpoint (CORS/origin protected)
    permission_classes = []

    async def post(self, request, *args, **kwargs):
        # 1. Validate request payload using DRF serializer
        serializer = ExplainStreamSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "error": "Validation failed",
                    "code": "VALIDATION_ERROR",
                    "details": [
                        {"field": field, "message": errors[0]}
                        for field, errors in serializer.errors.items()
                    ],
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        validated_data = serializer.validated_data
        orchestrator = AIOrchestrator()

        # 2. Return StreamingHttpResponse wrapping the async generator
        response = StreamingHttpResponse(
            orchestrator.stream_explanation(validated_data),
            content_type="text/event-stream; charset=utf-8",
        )
        response["Cache-Control"] = "no-cache, no-transform"
        response["Connection"] = "keep-alive"
        response["X-Accel-Buffering"] = "no"
        return response
```

### 3.2 Async Event Generator & SSE Wire Protocol
The `AIOrchestrator` generates chunked events strictly conforming to `CURRENT_API_CONTRACTS.md`:

```python
# apps/core/utils/sse.py
import json

def format_sse(event: str, data: dict) -> str:
    """Format event name and data according to W3C SSE standard."""
    json_payload = json.dumps(data, separators=(',', ':'))
    # Ensure any newlines inside JSON are properly prefixed if necessary
    lines = json_payload.split('\n')
    data_block = "\n".join(f"data: {line}" for line in lines)
    return f"event: {event}\n{data_block}\n\n"
```

```python
# apps/ai_engine/services/orchestrator.py
import time
import uuid
from typing import AsyncGenerator
from apps.core.utils.sse import format_sse
from .gemini import GeminiProvider
from .groq import GroqProvider

class AIOrchestrator:
    def __init__(self):
        self.gemini = GeminiProvider()
        self.groq = GroqProvider()

    async def stream_explanation(self, data: dict) -> AsyncGenerator[str, None]:
        request_id = f"req_{uuid.uuid4()}"
        requested_provider = data.get("provider") or "gemini"
        
        primary = self.gemini if requested_provider == "gemini" else self.groq
        fallback = self.groq if requested_provider == "gemini" else self.gemini

        delta_count = 0
        active_provider = primary

        try:
            # Emit start event
            yield format_sse("start", {
                "requestId": request_id,
                "provider": active_provider.name,
                "model": data.get("model") or active_provider.default_model,
                "timestamp": int(time.time() * 1000)
            })

            # Stream deltas from provider
            async for chunk in active_provider.generate_stream(data):
                delta_count += 1
                yield format_sse("delta", {"text": chunk})

            # Emit done event
            yield format_sse("done", {
                "requestId": request_id,
                "provider": active_provider.name,
                "model": data.get("model") or active_provider.default_model,
                "usage": active_provider.last_usage,
                "timestamp": int(time.time() * 1000)
            })

        except Exception as err:
            # Pre-stream failover: ONLY permitted if 0 deltas were emitted
            if delta_count == 0 and fallback.is_available():
                try:
                    active_provider = fallback
                    yield format_sse("start", {
                        "requestId": request_id,
                        "provider": active_provider.name,
                        "model": data.get("model") or active_provider.default_model,
                        "timestamp": int(time.time() * 1000)
                    })

                    async for chunk in active_provider.generate_stream(data):
                        delta_count += 1
                        yield format_sse("delta", {"text": chunk})

                    yield format_sse("done", {
                        "requestId": request_id,
                        "provider": active_provider.name,
                        "model": data.get("model") or active_provider.default_model,
                        "usage": active_provider.last_usage,
                        "timestamp": int(time.time() * 1000)
                    })
                    return
                except Exception as fallback_err:
                    err = fallback_err

            # Emit standardized error event
            yield format_sse("error", {
                "code": "UPSTREAM_AI_ERROR",
                "message": str(err),
                "retryable": True,
                "timestamp": int(time.time() * 1000)
            })
```

---

## 4. PostgreSQL ORM Modeling & Schema Fidelity

The models in `apps/knowledge/models.py` strictly map to the tables created by `backend/schema.sql`.

```python
# apps/knowledge/models.py
import uuid
from django.db import models
from django.contrib.postgres.fields import ArrayField

class UnderstandingStatus(models.TextChoices):
    NOT_REVIEWED = 'not_reviewed', 'Not Reviewed'
    LEARNING = 'learning', 'Learning'
    UNDERSTOOD = 'understood', 'Understood'
    NEEDS_REVISION = 'needs_revision', 'Needs Revision'

class RelationshipType(models.TextChoices):
    PREREQUISITE = 'prerequisite', 'Prerequisite'
    RELATED = 'related', 'Related'
    ADVANCED = 'advanced', 'Advanced'
    ALTERNATIVE = 'alternative', 'Alternative'
    CONFUSED_WITH = 'confused_with', 'Confused With'

class User(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    client_id = models.CharField(max_length=255, unique=True)
    email = models.EmailField(null=True, blank=True)
    display_name = models.CharField(max_length=255, null=True, blank=True)
    preferences = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'

class Concept(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='concepts')
    client_id = models.CharField(max_length=255)
    term = models.CharField(max_length=500)
    definition = models.TextField(null=True, blank=True)
    status = models.CharField(
        max_length=32,
        choices=UnderstandingStatus.choices,
        default=UnderstandingStatus.NOT_REVIEWED
    )
    category = models.CharField(max_length=255, null=True, blank=True)
    tags = ArrayField(models.TextField(), default=list, blank=True)
    review_count = models.IntegerField(default=0)
    last_reviewed_at = models.DateTimeField(null=True, blank=True)
    next_review_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'concepts'
        constraints = [
            models.UniqueConstraint(fields=['user', 'client_id'], name='unique_user_client_concept')
        ]

class Explanation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name='explanations')
    level = models.CharField(max_length=50)
    content = models.TextField()
    provider = models.CharField(max_length=100, null=True, blank=True)
    model = models.CharField(max_length=100, null=True, blank=True)
    key_points = models.JSONField(default=list, blank=True)
    code_examples = models.JSONField(default=list, blank=True)
    rating = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'explanations'

class ConceptRelation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name='outgoing_relations')
    target_concept = models.ForeignKey(Concept, on_delete=models.CASCADE, related_name='incoming_relations')
    relation_type = models.CharField(max_length=32, choices=RelationshipType.choices)
    strength = models.DecimalField(max_digits=3, decimal_places=2, default=1.0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'concept_relations'
        constraints = [
            models.UniqueConstraint(
                fields=['source_concept', 'target_concept', 'relation_type'],
                name='unique_concept_relation'
            )
        ]

class ExplorationEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='exploration_events')
    event_type = models.CharField(max_length=100)
    term = models.CharField(max_length=500, null=True, blank=True)
    context_snippet = models.TextField(null=True, blank=True)
    page_url = models.CharField(max_length=2048, null=True, blank=True)
    page_title = models.CharField(max_length=1000, null=True, blank=True)
    event_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'exploration_events'

class SyncLog(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sync_logs')
    client_device_id = models.CharField(max_length=255, null=True, blank=True)
    concepts_synced = models.IntegerField(default=0)
    relations_synced = models.IntegerField(default=0)
    status = models.CharField(max_length=50)
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sync_logs'
```

---

## 5. Middleware & Security Implementation

### 5.1 Private Network Access (PNA) Middleware
In Chrome MV3, requests from public webpages to `http://localhost:3000` trigger a preflight containing `Access-Control-Request-Private-Network: true`. Django must respond with `Access-Control-Allow-Private-Network: true`.

```python
# apps/core/middleware/pna.py
class PrivateNetworkAccessMiddleware:
    """
    Injects Access-Control-Allow-Private-Network header to satisfy Chrome
    Private Network Access (PNA) requirements for localhost communication.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["Access-Control-Allow-Private-Network"] = "true"
        return response
```

### 5.2 CORS Configuration (`django-cors-headers`)
Configured in `settings.py`:
```python
CORS_ALLOW_ALL_ORIGINS = True  # Necessary because Curio operates on arbitrary web pages
CORS_ALLOW_METHODS = [
    "GET", "POST", "PUT", "DELETE", "OPTIONS"
]
CORS_ALLOW_HEADERS = [
    "content-type",
    "authorization",
    "x-user-id",
    "x-curio-client",
]
CORS_PREFLIGHT_MAX_AGE = 86400
```

---

## 6. Official AI SDK Integration Strategy

### 6.1 Google Gen AI Python SDK (`google-genai`)
We use the official next-generation `google-genai` Python library:
```python
# apps/ai_engine/services/gemini.py
from google import genai
from google.genai import types

class GeminiProvider:
    def __init__(self, api_key: str, model: str = "gemini-3.5-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.name = "gemini"

    async def generate_stream(self, data: dict):
        system_instruction, contents = build_gemini_prompt(data)
        
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.3,
            max_output_tokens=2048,
        )

        response = await self.client.aio.models.generate_content_stream(
            model=self.model,
            contents=contents,
            config=config,
        )

        async for chunk in response:
            if chunk.text:
                yield chunk.text
```

### 6.2 Groq Python SDK (`groq`)
Using `groq.AsyncGroq`:
```python
# apps/ai_engine/services/groq.py
from groq import AsyncGroq

class GroqProvider:
    def __init__(self, api_key: str, model: str = "openai/gpt-oss-120b"):
        self.client = AsyncGroq(api_key=api_key)
        self.model = model
        self.name = "groq"

    async def generate_stream(self, data: dict):
        messages = build_groq_messages(data)
        
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
            max_tokens=2048,
            stream=True,
        )

        async for chunk in stream:
            content = chunk.choices[0].delta.content
            if content:
                yield content
```

---

## 7. Operational Execution Matrix

| Requirement | Implementation Component |
| :--- | :--- |
| **Port & Binding** | Runs on `0.0.0.0:3000` via Uvicorn (`uvicorn curio_project.asgi:application --host 0.0.0.0 --port 3000`) |
| **Database Connection** | Connects to `postgres:5432/curio_db` using `psycopg` (version 3 binary) |
| **Failover Mechanism** | Coordinated in `AIOrchestrator` before emitting any chunk |
| **Prompt Injection Protection** | Strict XML delimiters `<untrusted_webpage_content>` |
| **Testing Strategy** | Pytest async tests checking exact SSE byte stream matching |

