# CURIO — BACKEND MIGRATION ROADMAP: EXPRESS.JS TO DJANGO

**Document Version:** 1.0.0  
**Author:** Principal Software Architect  
**Migration Strategy:** Parallel Development, Zero Downtime, Contract Parity  
**Target Completion:** Multi-Phase Structured Execution  

---

## 1. Executive Migration Strategy

This roadmap details the sequential execution plan for migrating Curio's backend from Node.js (Express) to Python (Django 6.1.3 + DRF 3.18.3). 

### Guiding Principles:
1. **Parallel Coexistence:** The legacy Node.js backend under `backend/` remains completely operational throughout all migration phases. The new Django backend is authored inside `backend_django/`.
2. **Zero Frontend Modifications:** The Chrome Extension frontend remains strictly untouched.
3. **Strict Contract Compliance:** All endpoints must achieve 100% parity with `CURRENT_API_CONTRACTS.md`.
4. **Instant Rollback:** If any unforeseen issue emerges during deployment, switching back to the Node.js backend requires simply toggling the running container or port binding.

---

## 2. 10-Phase Detailed Execution Plan

```mermaid
flowchart TD
    P1["Phase 1: Architecture Audit & Sign-off (Current)"] --> P2["Phase 2: Scaffolding & Environment"]
    P2 --> P3["Phase 3: Database & ORM Mapping"]
    P3 --> P4["Phase 4: Health, PNA & CORS"]
    P4 --> P5["Phase 5: AI Engine & Async SSE Streaming"]
    P5 --> P6["Phase 6: Knowledge Vault & Intelligence"]
    P6 --> P7["Phase 7: Automated Test Suite & Parity"]
    P7 --> P8["Phase 8: Parallel Run & E2E Validation"]
    P8 --> P9["Phase 9: Port 3000 Cutover & Monitoring"]
    P9 --> P10["Phase 10: Node.js Backend Retirement"]
```

---

### Phase 1: Architecture Review & Project Sign-Off
- **Status:** **Completed**
- **Objectives:**
  - Audit all Express routes, controllers, middleware, and services.
  - Diagnose the generic fallback explanations observed in browser testing ("movies" / "dubbed").
  - Formulate strict API contract specifications (`CURRENT_API_CONTRACTS.md`).
  - Design Django ASGI target architecture (`DJANGO_TARGET_ARCHITECTURE.md`).
  - Deliver comprehensive technical audit report (`DJANGO_MIGRATION_AUDIT.md`).
- **Deliverables:**
  - `DJANGO_MIGRATION_AUDIT.md`
  - `CURRENT_API_CONTRACTS.md`
  - `DJANGO_TARGET_ARCHITECTURE.md`
  - `MIGRATION_ROADMAP.md`
- **Gate:** User review and formal approval to begin Phase 2.

---

### Phase 2: Django Scaffolding & Virtual Environment Setup
- **Objectives:**
  - Initialize the `backend_django/` directory.
  - Create Python virtual environment (`.venv`) using Python 3.12 / 3.13.
  - Define `pyproject.toml` and pinned `requirements.txt`:
    - `django==6.1.3`
    - `djangorestframework==3.18.3`
    - `uvicorn[standard]>=0.32.0`
    - `psycopg[binary]>=3.2.0`
    - `google-genai>=1.0.0`
    - `groq>=0.15.0`
    - `django-cors-headers>=4.6.0`
    - `django-environ>=0.12.0`
  - Configure Django project settings (`curio_project/settings.py`) with environment variable loading.
  - Set up `curio_project/asgi.py` for ASGI Uvicorn execution.
- **Verification:** Uvicorn boots successfully with `uvicorn curio_project.asgi:application --port 8000`.

---

### Phase 3: PostgreSQL ORM Modeling & Schema Synchronization
- **Objectives:**
  - Connect Django to the existing PostgreSQL database (`curio_db` in `curio-postgres`).
  - Create `apps/knowledge/models.py` strictly matching `schema.sql`:
    - `User`, `Concept`, `Explanation`, `ConceptRelation`, `ExplorationEvent`, `SyncLog`.
  - Handle Postgres custom enums (`understanding_status`, `relationship_type`) and GIN indexes.
  - Run initial migrations using `python manage.py migrate --fake-initial` so existing tables are acknowledged without data loss.
- **Verification:** Querying `Concept.objects.count()` via `python manage.py shell` executes without errors.

---

### Phase 4: Core, Health Check, PNA & CORS Implementation
- **Objectives:**
  - Implement `apps/core/middleware/pna.py` for Chrome Private Network Access preflights.
  - Configure `django-cors-headers` to permit Chrome Extension requests and arbitrary tab origins.
  - Implement `HealthCheckView` mounted at `/health` and `/api/v1/health`.
  - Verify PostgreSQL ping and AI provider credential availability in the health response.
- **Verification:**
  - `curl -i http://localhost:8000/api/v1/health` returns HTTP 200 with matching JSON schema.
  - Chrome PNA preflight test: `curl -i -X OPTIONS http://localhost:8000/api/v1/health -H "Access-Control-Request-Private-Network: true"` returns header `Access-Control-Allow-Private-Network: true`.

---

### Phase 5: AI Engine & Async SSE Streaming Implementation
- **Objectives:**
  - Port `promptBuilder.js` to `apps/ai_engine/prompt_builder.py` with XML `<untrusted_webpage_content>` sanitization and depth instructions.
  - Implement `GeminiProvider` using official `google-genai` Python SDK (`client.aio.models.generate_content_stream`).
  - Implement `GroqProvider` using official `groq` Python SDK (`AsyncGroq.chat.completions.create(stream=True)`).
  - Implement `AIOrchestrator` with pre-stream provider failover (`deltaCount == 0`).
  - Build `ExplainStreamView` (`POST /api/v1/explain/stream`) and `FollowUpStreamView` (`POST /api/v1/explain/follow-up/stream`) using `StreamingHttpResponse`.
  - Ensure exact SSE wire formatting: `start`, `delta`, `done`, `error`.
- **Verification:**
  - Testing streaming via `curl -N -X POST http://localhost:8000/api/v1/explain/stream -H "Content-Type: application/json" -d '{"selectedText":"iterables","explanationLevel":"intermediate"}'` yields progressive SSE text chunks.

---

### Phase 6: Knowledge Vault Sync & Learning Intelligence Port
- **Objectives:**
  - Port static knowledge graph (`backend/src/services/knowledgeGraph.js`) to `apps/knowledge/knowledge_graph.py`.
  - Implement `SyncView` (`POST /api/v1/sync`): atomic bulk upsert with client-ID conflict resolution.
  - Implement `ConceptListView` (`GET /api/v1/concepts`): filtered by `x-user-id` header.
  - Implement `UserDataPurgeView` (`DELETE /api/v1/user/data`): GDPR complete cascade purge.
  - Implement `ConceptAnalysisView` (`POST /api/v1/learning/analyze-concept`): LLM relationship analysis with curated graph fallback.
- **Verification:**
  - Syncing mock cards via `curl -X POST http://localhost:8000/api/v1/sync` updates PostgreSQL records accurately.
  - Retrieval via `curl -H "x-user-id: <uuid>" http://localhost:8000/api/v1/concepts` returns populated concepts.

---

### Phase 7: Automated Test Suite & Contract Parity Verification
- **Objectives:**
  - Develop automated test suite under `backend_django/tests/` using `pytest`, `pytest-django`, and `pytest-asyncio`.
  - Test suite coverage:
    - Serializer validation boundaries (empty text, invalid enums, length limits).
    - SSE streaming chunk parsing and event ordering.
    - Provider failover when primary provider fails before first chunk.
    - Client cancellation handling.
    - PostgreSQL upsert conflict handling.
    - CORS and PNA preflight responses.
- **Verification:** 100% test pass rate on `pytest backend_django/tests/`.

---

### Phase 8: Parallel Run & End-to-End Extension Validation
- **Objectives:**
  - Run PostgreSQL in Docker (`curio-postgres`).
  - Run Django on port 3000 (with Node stopped) or port 5000 (verifying extension automatic port failover).
  - Test Chrome Extension directly in live browser sessions:
    - Highlighting "movies", "dubbed", and technical concepts on Wikipedia, MDN, and news sites.
    - Verifying that dynamic, crystalline streaming explanations appear without triggering the canned fallback heuristic.
    - Testing cognitive depth toggles (Simple, Intermediate, Advanced).
    - Testing follow-up Q&A turns.
    - Testing Knowledge Vault bookmarking and synchronization.
- **Verification:** Visual confirmation of real-time streaming LLM output in Chrome Extension overlay.

---

### Phase 9: Production Cutover, Containerization & Rollback Runbook
- **Objectives:**
  - Create production multi-stage `Dockerfile` in `backend_django/`.
  - Update `docker-compose.yml` to point the `backend` service to `backend_django`.
  - Document rollback procedure:
    - If any issue arises, changing `docker-compose.yml` build context back to `./backend` restores the Node.js service immediately.
- **Verification:** Container build `docker compose build backend` succeeds and launches cleanly.

---

### Phase 10: Express Backend Retirement Criteria
The legacy Node.js backend will only be decommissioned once all the following criteria are met:
- [ ] Django backend has executed in active testing for at least 7 consecutive days with zero critical errors.
- [ ] 100% test pass rate across unit, integration, and contract tests.
- [ ] Extension users confirm zero regressions in latency, streaming smoothness, or sync operations.
- [ ] Codebase archive: `backend/` will be cleanly archived to a release branch (`archive/express-backend`) before removal from `main`.

---

## 3. Risk & Mitigation Matrix

| Risk Scenario | Probability | Impact | Mitigation Strategy |
| :--- | :---: | :---: | :--- |
| **Worker Blocking on SSE Streams** | High | Critical | Enforce ASGI + Uvicorn architecture exclusively; disallow synchronous WSGI workers. |
| **PNA Preflight Failure on Localhost** | Medium | High | Dedicated PNA middleware returning `Access-Control-Allow-Private-Network: true`. |
| **Schema Mismatch with Existing DB** | Low | High | Use `managed = True` with matching table names (`db_table = 'concepts'`) and fake initial migration. |
| **Stream Chunk Format Incompatibility** | Medium | High | Strict adherence to `CURRENT_API_CONTRACTS.md` with integration tests validating SSE parser. |
| **Unexpected Provider Failure** | Medium | Medium | Maintain pre-stream failover logic from Gemini to Groq (and vice-versa). |

---

## 4. Definition of Done for Initial Phase

1. Deliverables 1–4 (`DJANGO_MIGRATION_AUDIT.md`, `CURRENT_API_CONTRACTS.md`, `DJANGO_TARGET_ARCHITECTURE.md`, `MIGRATION_ROADMAP.md`) committed and presented to the user.
2. Clear explanation provided regarding why generic results ("movies" / "dubbed") occurred during unpacked extension testing.
3. User approval obtained before executing Phase 2 implementation.

