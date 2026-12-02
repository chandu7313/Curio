# CURIO — CURRENT API CONTRACTS & PROTOCOL SPECIFICATIONS

**Document Version:** 1.0.0  
**Author:** Principal Software Architect  
**Scope:** Strict API Contract Definition for Backend Migration (Node.js/Express → Python/Django)  
**Target Date:** November 2026  

---

## 1. Overview & Protocol Principles

To guarantee zero regression and zero code modifications on the Chrome Extension frontend (`src/`), the Django backend must implement these exact HTTP endpoints, request schemas, status codes, header expectations, and Server-Sent Event (SSE) wire protocols.

### Common Transport Standards
- **Base URL:** `http://localhost:3000` (with secondary port fallback to `http://localhost:5000` or `5001`).
- **Default Content-Type:** `application/json; charset=utf-8` (or `text/event-stream` for SSE).
- **CORS Requirements:**
  - `Access-Control-Allow-Origin: *` (or specific calling origin).
  - `Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS`.
  - `Access-Control-Allow-Headers: Content-Type, Authorization, x-user-id, x-curio-client`.
  - `Access-Control-Allow-Private-Network: true` (mandatory for Chrome Private Network Access preflights from webpage contexts to localhost).
- **Error Envelope Format:** All standard HTTP error responses must adhere to:
  ```json
  {
    "error": "Human-readable error description string",
    "code": "MACHINE_READABLE_ERROR_CODE",
    "details": [] 
  }
  ```

---

## 2. Endpoint Specifications

### 2.1 Explanation Streaming Endpoint

Streams an AI-generated explanation chunk-by-chunk using Server-Sent Events (SSE).

- **Method:** `POST`
- **Path:** `/api/v1/explain/stream`
- **Frontend Consumer:** `src/content/overlay/streamingClient.js` → `streamExplanationFromBackend()`

#### Headers
| Header | Required | Value / Description |
| :--- | :--- | :--- |
| `Content-Type` | Yes | `application/json` |
| `x-user-id` | No | Optional UUID identifier for personalization |

#### Request Body (JSON)
```json
{
  "selectedText": "iterables",
  "surroundingContext": "Python iterables are objects capable of returning their members one at a time...",
  "surroundingSentence": "Python iterables are objects capable of returning their members one at a time.",
  "pageTitle": "Python Data Model Documentation",
  "pageUrl": "https://docs.python.org/3/reference/datamodel.html",
  "contentType": "programming",
  "selectionType": "word",
  "explanationLevel": "intermediate",
  "provider": "gemini",
  "model": "gemini-3.5-flash"
}
```

#### Field Validation Rules
| Field | Type | Required | Constraints / Enums | Default |
| :--- | :--- | :--- | :--- | :--- |
| `selectedText` | string | **Yes** | Min 1 char, Max 5,000 chars | — |
| `surroundingContext` | string | No | Max 10,000 chars | `""` |
| `surroundingSentence`| string | No | Max 2,000 chars | `""` |
| `pageTitle` | string | No | Max 500 chars | `""` |
| `pageUrl` | string | No | Max 2,000 chars (Valid URL) | `""` |
| `contentType` | string | No | Enum: `programming_code`, `programming`, `technical_terminology`, `mathematical_expression`, `abbreviation`, `science`, `business`, `general_text` | `"general_text"` |
| `selectionType` | string | No | Enum: `word`, `phrase`, `sentence`, `paragraph`, `code_symbol`, `formula` | `"word"` |
| `explanationLevel` | string | No | Enum: `beginner`, `intermediate`, `advanced` | `"intermediate"` |
| `provider` | string | No | Enum: `gemini`, `groq` | Config default (`"gemini"`) |
| `model` | string | No | Max 100 chars; must be validated against allowed models | Config default |

#### Response Protocol (Server-Sent Events)
- **Status:** `200 OK`
- **Response Headers:**
  ```http
  Content-Type: text/event-stream; charset=utf-8
  Cache-Control: no-cache, no-transform
  Connection: keep-alive
  X-Accel-Buffering: no
  ```

#### SSE Event Sequence
The stream emits 4 possible event types formatted according to W3C SSE standard: `event: <name>\ndata: <json>\n\n`.

1. **`start` Event (Emitted immediately upon LLM stream initiation):**
   ```http
   event: start
   data: {"requestId":"req_3f29b0a1-432a-4a6c-b391-7f9104c86e01","provider":"gemini","model":"gemini-3.5-flash","timestamp":1731225600000}

   ```

2. **`delta` Event (Emitted progressively for each text fragment):**
   ```http
   event: delta
   data: {"text":"An **iterable** in Python is "}

   ```
   ```http
   event: delta
   data: {"text":"any object capable of returning its members one at a time."}

   ```

3. **`done` Event (Emitted when stream completes successfully, followed by stream closure):**
   ```http
   event: done
   data: {"requestId":"req_3f29b0a1-432a-4a6c-b391-7f9104c86e01","provider":"gemini","model":"gemini-3.5-flash","usage":{"promptTokens":142,"completionTokens":280,"totalTokens":422},"timestamp":1731225603500}

   ```

4. **`error` Event (Emitted if upstream provider fails after stream starts, followed by stream closure):**
   ```http
   event: error
   data: {"code":"UPSTREAM_AI_ERROR","message":"Upstream provider failed during generation.","retryable":true,"timestamp":1731225602000}

   ```

#### Pre-Stream Error Responses (Prior to SSE handshake)
If validation fails before the stream is opened:
- **Status:** `400 Bad Request`
- **Payload:**
  ```json
  {
    "error": "Validation failed: selectedText is required.",
    "code": "VALIDATION_ERROR",
    "details": [
      { "field": "selectedText", "message": "Required" }
    ]
  }
  ```

---

### 2.2 Follow-Up Question Streaming Endpoint

Allows the user to ask contextual follow-up questions about an active explanation session.

- **Method:** `POST`
- **Path:** `/api/v1/explain/follow-up/stream`
- **Frontend Consumer:** `src/content/overlay/streamingClient.js` → `streamFollowUpQuestionFromBackend()`

#### Headers
| Header | Required | Value / Description |
| :--- | :--- | :--- |
| `Content-Type` | Yes | `application/json` |

#### Request Body (JSON)
```json
{
  "sessionId": "session_8e2a1b9c-7a6b-4e1d-9f2e-0a1b2c3d4e5f",
  "selectedText": "iterables",
  "surroundingContext": "Python iterables are objects capable of returning their members one at a time...",
  "previousExplanation": "### Key Concept\nAn iterable in Python...",
  "summary": "Core container traversal protocol in Python.",
  "conversationHistory": [
    { "role": "user", "content": "How do iterables differ from iterators?" },
    { "role": "assistant", "content": "An iterable is a container; an iterator is the cursor with state..." }
  ],
  "question": "Can a dictionary be an iterable?",
  "explanationLevel": "intermediate",
  "provider": "gemini",
  "model": "gemini-3.5-flash"
}
```

#### Field Validation Rules
| Field | Type | Required | Constraints / Enums | Default |
| :--- | :--- | :--- | :--- | :--- |
| `sessionId` | string | **Yes** | Max 100 chars | — |
| `question` | string | **Yes** | Min 1 char, Max 2,000 chars | — |
| `selectedText` | string | **Yes** | Min 1 char, Max 5,000 chars | — |
| `surroundingContext` | string | No | Max 10,000 chars | `""` |
| `previousExplanation`| string | No | Max 10,000 chars | `""` |
| `summary` | string | No | Max 5,000 chars | `""` |
| `conversationHistory`| array | No | Max 10 items; items: `{ role: 'user'\|'assistant', content: string }` | `[]` |
| `explanationLevel` | string | No | Enum: `beginner`, `intermediate`, `advanced` | `"intermediate"` |
| `provider` | string | No | Enum: `gemini`, `groq` | Config default |
| `model` | string | No | Max 100 chars | Config default |

#### Response Protocol (Server-Sent Events)
Emits `start`, `delta`, `done`, and `error` SSE events identical to `/api/v1/explain/stream`.

---

### 2.3 System Health Endpoints

Verifies system operational readiness, PostgreSQL connection health, and AI provider configurations.

- **Methods:** `GET`
- **Paths:** `/health` and `/api/v1/health`
- **Frontend Consumer:** Backend discovery and failover check in `streamingClient.js` / Settings panel.

#### Headers
None required.

#### Success Response (`200 OK`)
When database is reachable and at least one AI provider is configured:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "uptimeSeconds": 1420.5,
  "timestamp": "2026-11-10T08:15:00.000Z",
  "services": {
    "database": {
      "status": "connected",
      "latencyMs": 2
    },
    "aiProviders": {
      "defaultProvider": "gemini",
      "failoverEnabled": true,
      "providers": {
        "gemini": {
          "configured": true,
          "model": "gemini-3.5-flash"
        },
        "groq": {
          "configured": true,
          "model": "openai/gpt-oss-120b"
        }
      }
    }
  }
}
```

#### Degraded Response (`503 Service Unavailable`)
When database is unreachable or no AI providers have valid API keys:
```json
{
  "status": "degraded",
  "version": "1.0.0",
  "uptimeSeconds": 45.2,
  "timestamp": "2026-11-10T08:15:30.000Z",
  "services": {
    "database": {
      "status": "disconnected",
      "error": "Connection to PostgreSQL refused."
    },
    "aiProviders": {
      "defaultProvider": "gemini",
      "failoverEnabled": false,
      "providers": {
        "gemini": { "configured": false, "error": "Missing GEMINI_API_KEY" },
        "groq": { "configured": false, "error": "Missing GROQ_API_KEY" }
      }
    }
  }
}
```

---

### 2.4 Knowledge Vault Batch Synchronization Endpoint

Synchronizes locally saved concepts and learning cards from `chrome.storage.local` to PostgreSQL.

- **Method:** `POST`
- **Path:** `/api/v1/sync` (and `/api/v1/learning/sync`)
- **Frontend Consumer:** `src/services/storage.js` / Knowledge Vault sync service

#### Headers
| Header | Required | Value / Description |
| :--- | :--- | :--- |
| `Content-Type` | Yes | `application/json` |
| `x-user-id` | No | Optional fallback UUID |

#### Request Body (JSON)
```json
{
  "userId": "a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11",
  "concepts": [
    {
      "id": "concept_1731225000000_a1b2c",
      "term": "Python Iterators",
      "definition": "An iterator is an object containing a countable number of values that can be traversed.",
      "status": "learning",
      "category": "Python",
      "tags": ["python", "oop", "iteration"],
      "reviewCount": 3,
      "lastReviewedAt": 1731225100000,
      "nextReviewAt": 1731311500000,
      "metadata": {
        "sourceUrl": "https://docs.python.org/3/tutorial/classes.html#iterators",
        "sourceTitle": "Python Tutorial"
      },
      "explanations": [
        {
          "level": "intermediate",
          "content": "### Python Iterators\nAn iterator implements __iter__() and __next__()...",
          "provider": "gemini",
          "model": "gemini-3.5-flash",
          "keyPoints": [
            "Must implement __iter__ and __next__",
            "Raises StopIteration when exhausted"
          ],
          "codeExamples": [
            {
              "language": "python",
              "code": "it = iter([1, 2, 3])\nprint(next(it))"
            }
          ]
        }
      ]
    }
  ]
}
```

#### Success Response (`200 OK`)
```json
{
  "status": "success",
  "syncedConceptsCount": 1,
  "timestamp": "2026-11-10T08:16:00.000Z"
}
```

#### Conflict Resolution Rule:
PostgreSQL performs an atomic upsert on the compound key `(user_id, client_id)`:
```sql
INSERT INTO concepts (user_id, client_id, term, definition, status, category, tags, review_count, last_reviewed_at, next_review_at, metadata, updated_at)
VALUES (...)
ON CONFLICT (user_id, client_id) DO UPDATE SET
  term = EXCLUDED.term,
  definition = EXCLUDED.definition,
  status = EXCLUDED.status,
  category = EXCLUDED.category,
  tags = EXCLUDED.tags,
  review_count = EXCLUDED.review_count,
  last_reviewed_at = EXCLUDED.last_reviewed_at,
  next_review_at = EXCLUDED.next_review_at,
  metadata = EXCLUDED.metadata,
  updated_at = NOW();
```

---

### 2.5 Synced Concepts Retrieval Endpoint

Fetches all saved concepts and associated explanations for a given user.

- **Method:** `GET`
- **Path:** `/api/v1/concepts` (and `/api/v1/learning/concepts`)
- **Frontend Consumer:** Knowledge Vault explorer UI

#### Headers
| Header | Required | Value / Description |
| :--- | :--- | :--- |
| `x-user-id` | **Yes** | User UUID (e.g. `a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11`) |

#### Success Response (`200 OK`)
```json
{
  "status": "success",
  "count": 1,
  "concepts": [
    {
      "id": "e2d8b4e7-4f91-4c28-98e1-5e2a3b4c5d6e",
      "clientId": "concept_1731225000000_a1b2c",
      "term": "Python Iterators",
      "definition": "An iterator is an object containing a countable number of values that can be traversed.",
      "status": "learning",
      "category": "Python",
      "tags": ["python", "oop", "iteration"],
      "reviewCount": 3,
      "lastReviewedAt": "2026-11-10T08:18:20.000Z",
      "nextReviewAt": "2026-11-11T08:18:20.000Z",
      "metadata": {
        "sourceUrl": "https://docs.python.org/3/tutorial/classes.html#iterators"
      },
      "explanations": [
        {
          "id": "f1c2d3e4-b5a6-4c7d-8e9f-0a1b2c3d4e5f",
          "level": "intermediate",
          "content": "### Python Iterators\n...",
          "provider": "gemini",
          "model": "gemini-3.5-flash",
          "keyPoints": ["Must implement __iter__ and __next__"],
          "codeExamples": []
        }
      ]
    }
  ]
}
```

#### Error Response: Missing Header (`400 Bad Request`)
```json
{
  "error": "Missing required header: x-user-id",
  "code": "MISSING_USER_ID"
}
```

---

### 2.6 User Data Deletion (GDPR / Privacy)

Permanently purges all user concepts, explanations, exploration events, and sync logs.

- **Method:** `DELETE`
- **Path:** `/api/v1/user/data` (and `/api/v1/learning/user/data`)
- **Frontend Consumer:** Settings Panel → "Delete Personal Data" button

#### Headers
| Header | Required | Value / Description |
| :--- | :--- | :--- |
| `x-user-id` | **Yes** | User UUID to be deleted |

#### Success Response (`200 OK`)
```json
{
  "status": "success",
  "message": "All user data successfully purged.",
  "deletedUserId": "a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11",
  "purgedAt": "2026-11-10T08:19:00.000Z"
}
```

---

### 2.7 Concept Relationship Analysis Endpoint

Dynamically evaluates relationships (prerequisite, related, advanced, alternative, confused_with) for a selected term using LLM completions with fallback to the curated Knowledge Graph.

- **Method:** `POST`
- **Path:** `/api/v1/learning/analyze-concept`
- **Frontend Consumer:** Adaptive Learning Intelligence Engine (Relationship Pill drawer & Knowledge Map)

#### Headers
| Header | Required | Value / Description |
| :--- | :--- | :--- |
| `Content-Type` | Yes | `application/json` |

#### Request Body (JSON)
```json
{
  "concept": "Iterables",
  "context": "Python iterables and generators in modern programming",
  "existingUserConcepts": ["for loops", "lists", "tuples"]
}
```

#### Success Response (`200 OK`)
```json
{
  "concept": "Iterables",
  "category": "Python",
  "relationships": [
    {
      "term": "Iterators",
      "relation": "advanced",
      "label": "Object that produces elements via __next__"
    },
    {
      "term": "Generators",
      "relation": "advanced",
      "label": "Functions that yield lazy iterable sequences"
    },
    {
      "term": "Lazy evaluation",
      "relation": "related",
      "label": "Deferred computation pattern"
    },
    {
      "term": "Iterators",
      "relation": "confused_with",
      "label": "Iterables produce iterators; iterators maintain state"
    }
  ],
  "learningRecommendations": [
    "Learn iterators next",
    "Understand generators",
    "Explore lazy evaluation"
  ],
  "source": "curated_graph"
}
```

---

## 3. Summary Contract Matrix

| Endpoint | Method | Input Format | Output Format | Handshake / Transport |
| :--- | :--- | :--- | :--- | :--- |
| `/api/v1/explain/stream` | `POST` | JSON (`ExplainStreamSchema`) | SSE (`start`, `delta`, `done`, `error`) | `text/event-stream` |
| `/api/v1/explain/follow-up/stream` | `POST` | JSON (`FollowUpStreamSchema`) | SSE (`start`, `delta`, `done`, `error`) | `text/event-stream` |
| `/health` & `/api/v1/health` | `GET` | None | JSON (`{ status, services }`) | `application/json` |
| `/api/v1/sync` | `POST` | JSON (`{ userId, concepts }`) | JSON (`{ status, syncedConceptsCount }`) | `application/json` |
| `/api/v1/concepts` | `GET` | Header (`x-user-id`) | JSON (`{ status, count, concepts }`) | `application/json` |
| `/api/v1/user/data` | `DELETE` | Header (`x-user-id`) | JSON (`{ status, message }`) | `application/json` |
| `/api/v1/learning/analyze-concept` | `POST` | JSON (`{ concept, context }`) | JSON (`{ concept, relationships }`) | `application/json` |

---

## 4. Contract Verification Guarantee

Any implementation in Django that passes these exact endpoint specifications will achieve 100% plug-and-play compatibility with the Chrome Extension without requiring any alterations to the frontend codebase.

