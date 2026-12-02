# Curio — Django Backend Architecture Specification

**Framework:** Django 6.1.3 + Django REST Framework 3.18.3  
**Server Protocol:** ASGI via Uvicorn 0.54.0  
**Database Driver:** `psycopg` 3.3.8 (PostgreSQL 16)  
**Location:** `backend_django/`  

---

## 1. Architectural Overview

The Curio Django backend is designed as a drop-in replacement for the Node.js Express server. It maintains 100% wire-protocol compatibility with the existing React Chrome Extension (Manifest V3) while taking full advantage of Python's ecosystem for AI orchestration, typed schemas, and asynchronous execution.

```mermaid
graph TD
    Client["Chrome Extension MV3 (React / Tailwind)"] -->|POST /api/v1/explain/stream (SSE)| Uvicorn["Uvicorn ASGI Server (:3000)"]
    Client -->|GET /api/v1/health| Uvicorn
    Client -->|POST /api/v1/sync| Uvicorn

    subgraph Backend_Django ["backend_django/"]
        Uvicorn --> ASGI["config.asgi:application"]
        ASGI --> CORSMiddleware["CorsMiddleware"]
        CORSMiddleware --> PNAMiddleware["PrivateNetworkAccessMiddleware"]
        PNAMiddleware --> SecurityMiddleware["SecurityMiddleware"]
        SecurityMiddleware --> URLRouter["URL Router (config.urls)"]

        URLRouter --> HealthView["apps.core.views.HealthCheckView"]
        URLRouter --> AIViews["apps.ai_engine.views"]
        URLRouter --> KnowledgeViews["apps.knowledge.views"]

        AIViews --> GenAISDK["google-genai Python SDK"]
        AIViews --> GroqSDK["groq Python SDK"]
        KnowledgeViews --> DjangoORM["Django ORM (psycopg 3)"]
    end

    DjangoORM --> PostgreSQL[("PostgreSQL 16 (curio_db)")]
```

---

## 2. Directory Layout & Module Responsibilities

```
backend_django/
├── manage.py                    # Django management CLI entrypoint
├── requirements.txt             # Pinned production and test dependencies
├── .env.example                 # Environment configuration template
├── pytest.ini                   # Pytest execution configuration
├── Dockerfile                   # Multi-stage production container
├── scripts/
│   └── run_dev.sh               # Local development launcher
├── config/                      # Project root configuration
│   ├── __init__.py
│   ├── urls.py                  # Root URL dispatcher
│   ├── asgi.py                  # ASGI application callable (Uvicorn entrypoint)
│   ├── wsgi.py                  # WSGI application callable (synchronous fallback)
│   └── settings/
│       ├── __init__.py          # Dynamic environment settings selector
│       ├── base.py              # Common configuration (DRF, CORS, PNA, Logging)
│       ├── development.py       # Local development overrides (DEBUG=True)
│       └── production.py        # Production hardening (SSL, Secure Cookies)
├── apps/
│   ├── core/                    # Core infrastructure, health, PNA, exceptions
│   │   ├── middleware/          # Private Network Access (PNA) middleware
│   │   ├── exceptions.py        # Unified JSON exception handler
│   │   ├── utils/               # SSE event formatting utilities
│   │   ├── views.py             # Health check endpoint
│   │   └── urls.py
│   ├── knowledge/               # Knowledge Vault & learning intelligence
│   │   └── models.py            # PostgreSQL ORM models (CurioUser, Concept, Explanation)
│   ├── ai_engine/               # AI explanation streaming & providers
│   ├── conversations/           # Multi-turn follow-up dialogue state
│   ├── accounts/                # User profile and client ID management
│   └── settings_api/            # User settings & preference persistence
└── tests/                       # Automated test suite (pytest-django)
    ├── conftest.py              # Test fixtures & API clients
    ├── test_health.py           # Health endpoint contract tests
    ├── test_settings.py         # Configuration validation tests
    ├── test_models.py           # PostgreSQL ORM integrity tests
    └── test_asgi.py             # ASGI protocol verification tests
```

---

## 3. ASGI Asynchronous Design

Traditional Django relies on WSGI, where worker threads are synchronous and blocking. Because AI streaming explanations take several seconds to complete, running on WSGI would exhaust the server worker pool within a few concurrent requests.

### Solution:
- **ASGI Mode Exclusively:** Django executes via Uvicorn in full ASGI mode (`config.asgi:application`).
- **Async Event Generators:** Streaming endpoints wrap asynchronous generators yielding SSE chunks formatted via `apps.core.utils.sse.format_sse_event()`.
- **Zero Blocking:** Thread pools remain available for incoming health checks and sync requests during active streaming sessions.

---

## 4. Middleware & Browser Security Stack

1. **`corsheaders.middleware.CorsMiddleware`:**
   - Mounted first in the middleware chain.
   - `CORS_ALLOW_ALL_ORIGINS = True` permits Chrome Extension content scripts executing inside arbitrary website origins.
   - Configured with standard headers including `x-user-id` and `x-curio-client`.
2. **`apps.core.middleware.pna.PrivateNetworkAccessMiddleware`:**
   - Injects `Access-Control-Allow-Private-Network: true` to satisfy Chrome's Private Network Access specification when web pages communicate with `localhost:3000`.
3. **`django.middleware.security.SecurityMiddleware`:**
   - Enforces X-Content-Type-Options (`nosniff`) and X-Frame-Options (`DENY`).

---

## 5. Unified Exception Handling Strategy

All DRF validation errors and unhandled server exceptions are intercepted by `apps.core.exceptions.custom_exception_handler`, guaranteeing consistent JSON responses:

```json
{
  "success": false,
  "error": "Human readable summary",
  "code": "VALIDATION_ERROR",
  "details": [
    { "field": "selectedText", "message": "This field is required." }
  ]
}
```

