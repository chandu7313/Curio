# CURIO — COMPLETE API MIGRATION MATRIX: EXPRESS.JS TO DJANGO

**Document Version:** 1.0.0  
**Target:** Curio Backend Migration (Node.js/Express 4.21.2 → Python/Django 6.1.3 + DRF 3.18.3)  
**Date:** November 2026  

---

## 1. Executive Summary

This document establishes the exhaustive API contract mapping between the legacy Node.js Express backend and the newly engineered Python Django backend. Every endpoint maintains **100% wire-level interface parity**: the Manifest V3 Chrome Extension frontend (`src/`) communicates identically with the Django server without requiring any frontend code changes.

---

## 2. API Endpoint Migration Matrix

| Express Endpoint | Django Endpoint | Verb | Auth Required | Legacy Handler | Django Handler & App | Status | Parity |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `/health` | `/health` | `GET` | None | `healthController.getHealth` | `apps.core.views.HealthCheckView` | 200 OK | 100% |
| `/api/v1/health` | `/api/v1/health` | `GET` | None | `healthController.getHealth` | `apps.core.views.HealthCheckView` | 200 OK | 100% |
| `/api/v1/explain/stream` | `/api/v1/explain/stream` | `POST` | None | `explainController.streamExplanation` | `apps.ai_engine.views.ExplainStreamView` | 200 OK (SSE) | 100% |
| `/api/v1/explain/follow-up/stream` | `/api/v1/explain/follow-up/stream` | `POST` | None | `explainController.streamFollowUp` | `apps.ai_engine.views.FollowUpStreamView` | 200 OK (SSE) | 100% |
| `/api/v1/sync` | `/api/v1/sync` | `POST` | None (UUID payload) | `learning.js:router.post('/sync')` | `apps.knowledge.views.SyncView` | 200 OK / 400 | 100% |
| `/api/v1/learning/sync` | `/api/v1/learning/sync` | `POST` | None (UUID payload) | `learning.js:router.post('/sync')` | `apps.knowledge.views.SyncView` | 200 OK / 400 | 100% |
| `/api/v1/concepts` | `/api/v1/concepts` | `GET` | `x-user-id` | `learning.js:router.get('/concepts')` | `apps.knowledge.views.ConceptListView` | 200 OK / 401 | 100% |
| `/api/v1/learning/concepts` | `/api/v1/learning/concepts` | `GET` | `x-user-id` | `learning.js:router.get('/concepts')` | `apps.knowledge.views.ConceptListView` | 200 OK / 401 | 100% |
| `/api/v1/learning/analyze-concept` | `/api/v1/learning/analyze-concept` | `POST` | None | `learning.js:router.post('/analyze-concept')` | `apps.knowledge.views.ConceptAnalysisView` | 200 OK / 400 | 100% |
| `/api/v1/user/data` | `/api/v1/user/data` | `DELETE` | `x-user-id` | `learning.js:router.delete('/user/data')` | `apps.accounts.views.UserDataWipeView` | 200 OK / 401 | 100% |
| `/api/v1/learning/user/data` | `/api/v1/learning/user/data` | `DELETE` | `x-user-id` | `learning.js:router.delete('/user/data')` | `apps.accounts.views.UserDataWipeView` | 200 OK / 401 | 100% |
| *New* | `/api/v1/settings` | `GET` / `PATCH` | `x-user-id` | *N/A (in-storage)* | `apps.settings_api.views.UserSettingsView` | 200 OK / 401 | Native |
| *New* | `/api/v1/analytics/event` | `POST` | `x-user-id` | *N/A (in-storage)* | `apps.analytics.views.AnalyticsEventView` | 201 Created | Native |
| *New* | `/api/v1/analytics/stats` | `GET` | `x-user-id` | *N/A (in-storage)* | `apps.analytics.views.AnalyticsStatsView` | 200 OK / 401 | Native |

---

## 3. Detailed Endpoint Contracts

### 3.1 Health Check Endpoints
- **Endpoints:** `GET /health`, `GET /api/v1/health`
- **Query Parameters:** `?detail=true` (optional)
- **Response Format:**
  ```json
  {
    "success": true,
    "service": "Curio Django API",
    "status": "healthy",
    "services": {
      "database": {
        "status": "connected"
      },
      "aiProviders": {
        "defaultProvider": "gemini",
        "geminiConfigured": true,
        "groqConfigured": true
      }
    }
  }
  ```
- **Security Check:** Ensures zero API keys or sensitive connection strings are exposed in output.

---

### 3.2 Streaming Explanation Endpoint
- **Endpoint:** `POST /api/v1/explain/stream`
- **Headers:** `Content-Type: application/json`
- **Request Body:**
  ```json
  {
    "selectedText": "Python Iterators",
    "surroundingContext": "Iterators implement __iter__ and __next__.",
    "surroundingSentence": "An iterator is an object containing countable values.",
    "pageTitle": "Python Documentation",
    "pageUrl": "https://docs.python.org/3/tutorial/classes.html#iterators",
    "explanationLevel": "intermediate",
    "provider": "gemini"
  }
  ```
- **Response Protocol:** Server-Sent Events (`text/event-stream`), `Cache-Control: no-cache, no-transform`, `X-Accel-Buffering: no`, `Access-Control-Allow-Private-Network: true`.
- **Event Flow:**
  1. `event: metadata` -> `{"provider": "gemini", "model": "gemini-3.5-flash"}`
  2. `event: delta` -> `{"delta": "In Python, an iterator..."}`
  3. `event: done` -> `{"provider": "gemini", "usage": {"promptTokens": 120, "completionTokens": 340}}`

---

### 3.3 Streaming Follow-Up Endpoint
- **Endpoint:** `POST /api/v1/explain/follow-up/stream`
- **Request Body:**
  ```json
  {
    "selectedText": "Python Iterators",
    "surroundingContext": "Iterators implement __iter__ and __next__.",
    "question": "How do I create a custom iterator class?",
    "previousExplanation": "...",
    "history": [
      {"role": "user", "content": "What is an iterator?"},
      {"role": "assistant", "content": "An object that returns data..."}
    ],
    "explanationLevel": "intermediate",
    "provider": "gemini"
  }
  ```
- **Response Protocol:** Same SSE protocol. Supports multi-turn alternating message arrays, bounded history truncation (max 6 turns), and summary context injection.

---

### 3.4 Personal Knowledge Vault Synchronization
- **Endpoints:** `POST /api/v1/sync` & `POST /api/v1/learning/sync`
- **Request Body:**
  ```json
  {
    "userId": "d3b07384-d113-4607-b9c1-4b13009696b0",
    "concepts": [
      {
        "id": "c_1730000000_abc",
        "term": "Memoization",
        "selectedText": "Technique to cache expensive function calls",
        "category": "Algorithms",
        "understandingLevel": "reviewing",
        "isSaved": true,
        "notes": "Key for recursive algorithms",
        "exploreCount": 2,
        "firstExploredAt": 1730000000000,
        "lastExploredAt": 1730005000000,
        "sourceUrl": "https://en.wikipedia.org/wiki/Memoization",
        "sourceTitle": "Memoization - Wikipedia",
        "explanation": {
          "title": "Memoization",
          "summary": "Caching deterministic function returns.",
          "keyPoints": ["Pure functions only", "Space-time tradeoff"],
          "mode": "intermediate"
        },
        "relatedConcepts": [
          {
            "term": "Pure functions",
            "relation": "prerequisite",
            "label": "Required for safe caching"
          }
        ]
      }
    ]
  }
  ```
- **Response Body:**
  ```json
  {
    "success": true,
    "data": {
      "syncedRecords": 1,
      "serverTimestamp": 1731400000000
    }
  }
  ```

---

### 3.5 Personal Glossary Retrieval
- **Endpoints:** `GET /api/v1/concepts` & `GET /api/v1/learning/concepts`
- **Headers:** `x-user-id: <UUID>`
- **Response Body:**
  ```json
  {
    "success": true,
    "data": [
      {
        "id": "c_1730000000_abc",
        "term": "Memoization",
        "selected_text": "Technique to cache expensive function calls",
        "category": "Algorithms",
        "understanding_level": "reviewing",
        "is_saved": true,
        "notes": "Key for recursive algorithms",
        "explore_count": 2,
        "first_explored_at": 1730000000000,
        "last_explored_at": 1730005000000,
        "source_url": "https://en.wikipedia.org/wiki/Memoization",
        "source_title": "Memoization - Wikipedia"
      }
    ]
  }
  ```

---

### 3.6 User Data Erasure (GDPR / Privacy Compliance)
- **Endpoints:** `DELETE /api/v1/user/data` & `DELETE /api/v1/learning/user/data`
- **Headers:** `x-user-id: <UUID>`
- **Response Body:**
  ```json
  {
    "success": true,
    "message": "All personal learning data deleted from server."
  }
  ```

---

### 3.7 Concept Relationship Analysis
- **Endpoint:** `POST /api/v1/learning/analyze-concept`
- **Request Body:**
  ```json
  {
    "term": "Iterators",
    "context": "Python iterators implement the iterator protocol.",
    "category": "Python",
    "provider": "gemini"
  }
  ```
- **Response Body:**
  ```json
  {
    "success": true,
    "data": {
      "term": "Iterators",
      "category": "Python",
      "relationships": [
        {
          "term": "Iterables",
          "relation": "prerequisite",
          "label": "Must understand collection before stateful traversal",
          "isInferred": false
        },
        {
          "term": "Generators",
          "relation": "advanced",
          "label": "Syntactic sugar for writing iterators easily",
          "isInferred": false
        }
      ],
      "recommendations": [
        {
          "term": "Iterables",
          "action": "Learn Iterables (Prerequisite)",
          "reason": "Must understand collection before stateful traversal",
          "relation": "prerequisite",
          "isSaved": false
        }
      ]
    }
  }
  ```

---

## 4. Header & Security Middleware Parity
1. **Private Network Access (PNA):** Injected by `apps.core.middleware.pna.PrivateNetworkAccessMiddleware` returning `Access-Control-Allow-Private-Network: true` on all preflight and direct requests.
2. **CORS:** Configured to permit all browser origins and Chrome extension protocol scheme (`chrome-extension://*`) with 24-hour preflight caching.
3. **Allowed Headers:** `Content-Type, Authorization, x-user-id, x-curio-client`.

