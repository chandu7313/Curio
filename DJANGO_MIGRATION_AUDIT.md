# CURIO — COMPLETE BACKEND MIGRATION AUDIT: EXPRESS.JS TO DJANGO

**Document Version:** 1.0.0  
**Author:** Principal Software Architect  
**Target:** Curio Backend (Node.js/Express → Python/Django 6.1.3 + DRF 3.18.3)  
**Date:** November 2026  

---

## 1. Executive Summary & Audit Context

Curio is an in-situ contextual learning and explanation intelligence system delivered as a Chrome Extension (Manifest V3) backed by an API server and PostgreSQL database. The backend is currently implemented in **Node.js (v22 ESM) with Express 4.21.2**.

The objective of this project is to completely replace the Node.js + Express backend with a **high-performance, production-grade Python + Django backend** while keeping the frontend strictly untouched (pure JavaScript ES6+, React 19 JSX, Tailwind CSS, Vite). The Node.js backend (`backend/`) will remain fully functional and intact during the transition to ensure zero downtime and safe rollback.

### Diagnostic Analysis of User Screenshot Results ("movies" & "dubbed")

During user browser testing with the unpacked extension, highlighting the terms **"movies"** and **"dubbed"** resulted in generic template explanations:
> *"In simple terms, this concept refers to an important idea or mechanism related to 'Movierulz App'. It helps organize information and achieve clear results."*
> * **Key Insights:**
>   - *Easy to understand once you break it down into smaller parts.*
>   - *Works together with the surrounding sentences to convey key meaning.*
>   - *Widely used in everyday technical and educational reading.*

#### Root Cause Identification:
1. **Network Disconnect:** When the extension attempted to fetch streaming explanations via `POST http://localhost:3000/api/v1/explain/stream` (with port fallback `http://localhost:5000/api/v1/explain/stream`), no backend server was actively listening on either port.
2. **Graceful Offline Heuristic Fallback:** In `src/content/overlay/streamingClient.js` (lines 124–142), the client catches the connection refusal:
   ```javascript
   } catch (_retryErr) {
     // Both ports offline: fallback gracefully to local contextual analyzer
     console.info('[Curio] Backend server unreachable; using local intelligence fallback.');
     return fallbackToLocalExplanation(context, level, callbacks);
   }
   ```
3. **Canned Template Generation:** `fallbackToLocalExplanation()` delegates to `src/content/overlay/mockExplainer.js` (line 536), which generates static heuristic text when neither the LLM backend nor a domain dictionary entry matches the selected term:
   ```javascript
   summary: `In simple terms, this concept refers to an important idea or mechanism${nearestHeading ? ` related to "${nearestHeading}"` : ''}. It helps organize information and achieve clear results.`
   ```
4. **Resolution:** Bootstrapping the live backend (whether Express or the new Django ASGI service) immediately restores dynamic, deep LLM explanations via Gemini 3.5 Flash or Groq.

---

## 2. Inventory of Existing Node.js / Express Backend Components

The audit inspected all files under `/Volumes/My Files/Projects/Curio/backend/` and `docker-compose.yml`.

### 2.1 Entrypoint & Server Bootstrap (`src/server.js`)
- **Runtime:** Node.js 22 (ES Modules, `"type": "module"`).
- **Port Management:** Default port `3000`, with automated macOS AirPlay collision fallback (detects `EADDRINUSE` on port 5000 and falls back to 3000, or 3000 to 5001).
- **Lifecycle Management:** Traps `SIGTERM` and `SIGINT`, closes HTTP listener gracefully, drains active connections, and exits.
- **Boot Diagnostics:** Validates `GEMINI_API_KEY`, `GROQ_API_KEY`, active models, default provider, and failover status on startup.

### 2.2 Express Application Setup (`src/app.js`)
- **Middleware Chain:**
  1. `helmet`: Sets security headers, including `Cross-Origin-Resource-Policy: cross-origin`.
  2. **Private Network Access (PNA):** Adds `Access-Control-Allow-Private-Network: true` to satisfy Chrome's Private Network Access specification when web pages communicate with localhost.
  3. `cors`: Configured to permit Chrome extension IDs (`chrome-extension://*`), local development servers (`http://localhost:*`, `http://127.0.0.1:*`), and external web page origins where Curio is active. Supports methods `GET, POST, PUT, DELETE, OPTIONS` and headers `Content-Type, Authorization, x-user-id, x-curio-client`.
  4. `express.json`: Request body parsing with a `1mb` maximum payload limit.
  5. `standardApiLimiter`: IP-based rate limiting (100 requests per 15 minutes by default).
  6. **Route Mounts:**
     - `/health` & `/api/v1/health` → `healthRouter`
     - `/api/v1/explain` → `explainRouter`
     - `/api/v1/learning` & `/api/v1/sync` → `learningRouter`
  7. `errorHandler`: Centralized error catching middleware returning standard JSON error envelopes.

### 2.3 Routing Layer (`src/routes/`)
| File | Mounted Path | Verb | Purpose | Controller/Handler |
| :--- | :--- | :--- | :--- | :--- |
| `health.js` | `/health`, `/api/v1/health` | `GET` | Health status & upstream provider readiness | `healthController.getHealth` |
| `explain.js` | `/api/v1/explain/stream` | `POST` | SSE Streaming explanation generation | `explainController.streamExplanation` |
| `explain.js` | `/api/v1/explain/follow-up/stream` | `POST` | SSE Streaming follow-up Q&A | `explainController.streamFollowUp` |
| `learning.js` | `/api/v1/learning/analyze-concept` | `POST` | Cognitive relationship analysis | Inline route handler |
| `learning.js` | `/api/v1/sync` | `POST` | Knowledge Vault batch synchronization | Inline route handler |
| `learning.js` | `/api/v1/concepts` | `GET` | Retrieve user synced concepts | Inline route handler |
| `learning.js` | `/api/v1/user/data` | `DELETE` | GDPR/Privacy: purge all user data | Inline route handler |

### 2.4 Controllers (`src/controllers/`)
- **`healthController.js`:**
  - Performs live PostgreSQL `SELECT 1` ping.
  - Checks Gemini and Groq API keys and configured models.
  - Returns `200 OK` (status: `healthy`) or `503 Service Unavailable` (status: `degraded`).
- **`explainController.js`:**
  - Validates request payload against Zod schemas.
  - Initializes SSE response headers (`initSSE`).
  - Dispatches to `ExplanationService` with client disconnect abort signals.

### 2.5 Validation Layer (`src/middleware/validation.js`)
Implemented with **Zod 3.24.2**:
- **`ExplainStreamSchema`:**
  - `selectedText`: string, 1 to 5,000 characters.
  - `surroundingContext`: optional string, max 10,000 characters.
  - `surroundingSentence`: optional string, max 2,000 characters.
  - `pageTitle`: optional string, max 500 characters.
  - `pageUrl`: optional string, max 2,000 characters (validated URL format).
  - `contentType`: enum (`programming_code`, `programming`, `technical_terminology`, `mathematical_expression`, `abbreviation`, `science`, `business`, `general_text`). Default: `general_text`.
  - `selectionType`: enum (`word`, `phrase`, `sentence`, `paragraph`, `code_symbol`, `formula`). Default: `word`.
  - `explanationLevel`: enum (`beginner`, `intermediate`, `advanced`). Default: `intermediate`.
  - `provider`: optional enum (`gemini`, `groq`).
  - `model`: optional string, max 100 characters.
- **`FollowUpStreamSchema`:**
  - `sessionId`: string (UUID or session identifier), max 100 characters.
  - `selectedText`: string, 1 to 5,000 characters.
  - `surroundingContext`: optional string, max 10,000 characters.
  - `previousExplanation`: optional string, max 10,000 characters.
  - `summary`: optional string, max 5,000 characters.
  - `conversationHistory`: array of `{ role: 'user' | 'assistant', content: string }`, max 10 entries.
  - `question`: string, 1 to 2,000 characters.
  - `explanationLevel`: enum (`beginner`, `intermediate`, `advanced`).
  - `provider`: optional enum (`gemini`, `groq`).
  - `model`: optional string.
- **`SyncRequestSchema`:**
  - `userId`: string (UUID format).
  - `concepts`: array of concept records (client ID, term, definition, mastery status, tags, timestamps).

### 2.6 AI Provider Integrations (`src/services/ai/`)
- **`aiProviderFactory.js`:**
  - Manages provider registry (`gemini`, `groq`).
  - Handles fallback provider selection (`getFallbackProvider`).
- **`providers/geminiProvider.js`:**
  - Implements direct REST streaming to Google Generative Language API endpoint:
    `POST https://generativelanguage.googleapis.com/v1beta/models/{model}:streamGenerateContent?alt=sse&key={apiKey}`
  - Active model: `gemini-3.5-flash` (or `gemini-1.5-flash`).
  - Features JSON and text streaming parsers, rate limit retry handling (`429`), and safety rating checks.
- **`providers/groqProvider.js`:**
  - Implements direct OpenAI-compatible SSE streaming to Groq API endpoint:
    `POST https://api.groq.com/openai/v1/chat/completions`
  - Active model: `openai/gpt-oss-120b` (or `llama-3.3-70b-versatile`).
- **`promptBuilder.js`:**
  - Enforces strict prompt injection boundaries by delimiting untrusted web page content in XML fences:
    `<untrusted_webpage_content>`
      `<selected_text>...</selected_text>`
      `<surrounding_context>...</surrounding_context>`
    `</untrusted_webpage_content>`
  - Dynamically builds cognitive depth instructions (`beginner`, `intermediate`, `advanced`) and domain-specific rules (`programming_code`, `mathematical_expression`, etc.).
- **`explanationService.js`:**
  - Orchestrates SSE lifecycle.
  - **Pre-stream failover policy:** If primary provider fails before emitting any delta (`deltaCount === 0`), it cleanly switches to the backup provider without disrupting the client. If an error occurs after `deltaCount > 0`, it emits an `error` SSE event to prevent content corruption.
- **`streamingService.js`:**
  - Handles follow-up streaming questions, conversation history assembly, and context management.

### 2.7 Knowledge Connections & Intelligence (`src/services/knowledgeGraph.js`)
- Contains a curated, normalized static knowledge graph covering programming concepts (Python iterables/iterators/generators, JavaScript async/promises/event loop, SQL, data structures, algorithms).
- Defines 5 canonical relationship types:
  - `prerequisite`
  - `related`
  - `advanced`
  - `alternative`
  - `confused_with`
- Backwards-compatible alias normalizers (`used_with` → `related`, `subconcept` → `advanced`, `paradigm` → `related`).
- Dynamic LLM relationship analysis in `POST /api/v1/learning/analyze-concept` with fallback to static knowledge graph.

### 2.8 Database Connection & Pooling (`src/db/pool.js`)
- Node.js `pg.Pool` connection pool.
- Reads `DATABASE_URL` (default: `postgresql://curio:curio_secret@localhost:5432/curio_db`).
- Pool configuration: `max: 20`, `idleTimeoutMillis: 30000`, `connectionTimeoutMillis: 5000`.

### 2.9 Streaming Protocol & Utilities (`src/utils/sse.js`)
- W3C SSE wire format over HTTP POST:
  - Headers: `Content-Type: text/event-stream`, `Cache-Control: no-cache, no-transform`, `Connection: keep-alive`, `X-Accel-Buffering: no`.
  - Format: `event: <name>\ndata: <json>\n\n`.
  - Events emitted: `start`, `delta`, `done`, `error`.
  - Chunk buffering that handles arbitrary network boundary cuts and newline normalization.

---

## 3. Database Schema Audit (`backend/schema.sql`)

The existing PostgreSQL schema defines 6 relational tables, 2 custom ENUM types, and full-text search indexes.

```mermaid
erDiagram
    users ||--o{ concepts : owns
    users ||--o{ exploration_events : logs
    users ||--o{ sync_logs : records
    concepts ||--o{ explanations : contains
    concepts ||--o{ concept_relations : source
    concepts ||--o{ concept_relations : target

    users {
        uuid id PK
        varchar client_id UK
        varchar email
        varchar display_name
        jsonb preferences
        timestamptz created_at
        timestamptz updated_at
    }

    concepts {
        uuid id PK
        uuid user_id FK
        varchar client_id
        varchar term
        text definition
        understanding_status status
        varchar category
        text[] tags
        integer review_count
        timestamptz last_reviewed_at
        timestamptz next_review_at
        jsonb metadata
        timestamptz created_at
        timestamptz updated_at
    }

    explanations {
        uuid id PK
        uuid concept_id FK
        varchar level
        text content
        varchar provider
        varchar model
        jsonb key_points
        jsonb code_examples
        integer rating
        timestamptz created_at
    }

    concept_relations {
        uuid id PK
        uuid source_concept_id FK
        uuid target_concept_id FK
        relationship_type relation_type
        decimal strength
        timestamptz created_at
    }

    exploration_events {
        uuid id PK
        uuid user_id FK
        varchar event_type
        varchar term
        text context_snippet
        varchar page_url
        varchar page_title
        jsonb event_data
        timestamptz created_at
    }

    sync_logs {
        uuid id PK
        uuid user_id FK
        varchar client_device_id
        integer concepts_synced
        integer relations_synced
        varchar status
        text error_message
        timestamptz created_at
    }
```

### Key Schema Characteristics:
1. **Enums:**
   - `understanding_status`: `'not_reviewed'`, `'learning'`, `'understood'`, `'needs_revision'`.
   - `relationship_type`: `'prerequisite'`, `'related'`, `'advanced'`, `'alternative'`, `'confused_with'`.
2. **Indexes & Search:**
   - Compound unique index: `UNIQUE (user_id, client_id)` on `concepts`.
   - GIN index on full-text search vector:
     `CREATE INDEX idx_concepts_fts ON concepts USING gin(to_tsvector('english', term || ' ' || coalesce(definition, '')));`
   - GIN index on `tags` array: `CREATE INDEX idx_concepts_tags ON concepts USING gin(tags);`.
3. **Cascades:**
   - `ON DELETE CASCADE` is enforced on foreign keys (`user_id`, `concept_id`, `source_concept_id`, `target_concept_id`).

---

## 4. Dependencies & Technology Stack Mapping

| Responsibility | Current Node.js / Express Implementation | Target Python / Django Implementation |
| :--- | :--- | :--- |
| **Framework** | Express 4.21.2 | Django 6.1.3 + Django REST Framework 3.18.3 |
| **Server / Protocol** | Node HTTP Server (`node src/server.js`) | ASGI via Uvicorn (`uvicorn curio_project.asgi:application`) |
| **Database ORM / Driver**| `pg` 8.13.1 + Raw SQL queries | Django ORM + `psycopg` (v3) |
| **SSE Streaming** | Express `res.write()` with `text/event-stream` | Django `StreamingHttpResponse` yielding SSE formatted chunks |
| **AI SDK: Gemini** | Upstream REST API fetch via native Node `fetch` | `google-genai` (official Google Gen AI Python SDK, async client) |
| **AI SDK: Groq** | Upstream REST API fetch via native Node `fetch` | `groq` (official Groq Python SDK, `AsyncGroq`) |
| **Validation** | Zod 3.24.2 | Django REST Framework Serializers (`rest_framework.serializers`) |
| **Security Headers** | `helmet` 8.0.0 | `django-csp` + Django Security Middleware |
| **CORS / PNA** | `cors` 2.8.5 | `django-cors-headers` + Custom PNA Middleware |
| **Rate Limiting** | `express-rate-limit` 7.5.0 | DRF Throttling (`ScopedRateThrottle` / `AnonRateThrottle`) |
| **Environment Config**| `dotenv` 16.4.7 + custom `config/env.js` | `django-environ` or `pydantic-settings` |
| **Testing** | Node native test runner (`node:test`) | `pytest` + `pytest-django` + `pytest-asyncio` |

---

## 5. Architectural Gap & Risk Analysis

1. **Async Streaming Architecture (ASGI vs WSGI):**
   - *Risk:* Traditional Django uses WSGI, where worker threads are synchronous and blocking. Running SSE streams on WSGI would exhaust the worker pool within a few concurrent requests.
   - *Mitigation:* The Django backend must run strictly in **ASGI mode** via **Uvicorn**, using asynchronous view generators (`async def stream_generator()`) that consume async iterators from `google-genai` and `groq`.
2. **Client-Side Connection Cancellation:**
   - *Risk:* In Express, `req.on('close')` fires when the user closes the popup or aborts the request. In Django ASGI, client disconnects must be monitored via the ASGI receive channel to cancel the LLM streaming task and prevent unnecessary token burn.
   - *Mitigation:* Implement an ASGI disconnect-aware streaming response wrapper.
3. **CORS and Private Network Access (PNA):**
   - *Risk:* Chrome enforces strict Private Network Access policies when public or extension contexts talk to `localhost:3000`. Missing `Access-Control-Allow-Private-Network` headers will cause browser fetch failures.
   - *Mitigation:* Implement a dedicated Django middleware for PNA headers alongside `django-cors-headers`.
4. **PostgreSQL Compatibility:**
   - *Risk:* The existing database was created by `schema.sql`. Django models must either map to these exact existing tables (`Meta: db_table = '...'`, `managed = False` or clean initial migration) without modifying column types or dropping data.
   - *Mitigation:* Use explicit Django model field mappings matching `schema.sql` (UUID primary keys, Postgres ArrayField, JSONField, Postgres Enums).
5. **Exact Wire Protocol Compatibility:**
   - *Risk:* Any variation in SSE event names (`start`, `delta`, `done`, `error`), JSON property keys, or newline counts will break `parseSSEBuffer()` in `streamingClient.js`.
   - *Mitigation:* Rigorously follow `CURRENT_API_CONTRACTS.md` with contract integration tests.

---

## 6. Audit Conclusion & Next Steps

The existing Express backend is compact, modular, and cleanly decoupled from the React/Vite Chrome Extension frontend. By adhering strictly to the documented API contracts and deploying Django 6.1.3 over ASGI with Uvicorn, the entire backend can be migrated with **zero frontend code modifications**.

Proceed to:
1. `CURRENT_API_CONTRACTS.md` for wire-level endpoint specifications.
2. `DJANGO_TARGET_ARCHITECTURE.md` for the target Django project architecture.
3. `MIGRATION_ROADMAP.md` for the phased implementation strategy.

