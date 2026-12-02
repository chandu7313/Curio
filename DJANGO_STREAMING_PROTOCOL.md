# Curio — Django Server-Sent Events (SSE) Streaming Protocol

**Protocol:** W3C Server-Sent Events over HTTP POST  
**Server Architecture:** Django 6.1.3 + ASGI (Uvicorn 0.54.0)  
**Client Consumer:** [`src/content/overlay/streamingClient.js`](file:///Volumes/My%20Files/Projects/Curio/src/content/overlay/streamingClient.js)  

---

## 1. Protocol Architecture & Transport

Curio uses HTTP POST Server-Sent Events (SSE) to deliver real-time token streaming from backend LLM providers directly into the Chrome Extension floating overlay.

```
Chrome Extension                     Django ASGI (Uvicorn)
      │                                       │
      │─── POST /api/v1/explain/stream ──────>│
      │    (Headers: application/json)        │
      │                                       │
      │<── HTTP 200 (text/event-stream) ──────│
      │                                       │
      │<── event: start ──────────────────────│ (metadata, requestId)
      │<── event: delta ──────────────────────│ (token chunk 1)
      │<── event: delta ──────────────────────│ (token chunk 2)
      │<── event: delta ──────────────────────│ (token chunk n)
      │<── event: done ───────────────────────│ (usage, completion)
      │                                       │
      ▼                                       ▼
```

### Response Headers
Every streaming response enforces the following mandatory HTTP headers:
```http
Content-Type: text/event-stream; charset=utf-8
Cache-Control: no-cache, no-transform
Connection: keep-alive
X-Accel-Buffering: no
Access-Control-Allow-Private-Network: true
```
- `no-transform` & `X-Accel-Buffering: no`: Informs reverse proxies (Nginx, Cloudflare) not to compress or buffer response chunks before forwarding.
- `Access-Control-Allow-Private-Network`: Satisfies Chrome's Private Network Access specification for extension-to-localhost communication.

---

## 2. Wire Event Specifications

All events strictly follow the W3C standard:
```
event: <event_type>\n
data: <json_string>\n\n
```

### Event 1: `start`
Dispatched immediately when the AI stream begins.
```http
event: start
data: {"requestId":"req_8a3f1b2c-4e5a-4b9d-9f2e-0a1b2c3d4e5f","provider":"gemini","model":"gemini-3.5-flash","timestamp":1731405600000}

```

### Event 2: `delta`
Dispatched incrementally for each text fragment produced by the model.
```http
event: delta
data: {"text":"An **iterable** is any Python object "}

```
```http
event: delta
data: {"text":"capable of returning its members one at a time."}

```

### Event 3: `done`
Dispatched upon clean completion of the generation, accompanied by token metrics. The connection is terminated immediately after.
```http
event: done
data: {"requestId":"req_8a3f1b2c-4e5a-4b9d-9f2e-0a1b2c3d4e5f","provider":"gemini","model":"gemini-3.5-flash","usage":{"inputTokens":124,"outputTokens":186,"totalTokens":310},"timestamp":1731405603200}

```

### Event 4: `error`
Dispatched if generation fails. The stream closes immediately following this event.
```http
event: error
data: {"code":"RATE_LIMITED","message":"Gemini rate limit exceeded. Please wait a moment before trying again.","retryable":true,"timestamp":1731405601500}

```

---

## 3. ASGI Implementation: `StreamingHttpResponse`

In traditional Django WSGI, returning a long-lived streaming response ties up an entire worker thread for the duration of the generation (often 3–8 seconds).

### Native ASGI Solution:
1. **Asynchronous Generator:**
   ```python
   async def stream_explanation(self, options):
       yield streaming_service.start_event(...)
       async for delta in active_provider.stream_explanation(options):
           yield streaming_service.delta_event(delta)
       yield streaming_service.done_event(...)
   ```
2. **`StreamingHttpResponse`:**
   ```python
   return StreamingHttpResponse(
       event_stream,
       content_type='text/event-stream; charset=utf-8',
   )
   ```
3. **Uvicorn Non-Blocking Multiplexing:**
   The ASGI event loop pauses execution only during upstream LLM network I/O (`await response_stream`), freeing worker resources to handle other concurrent requests simultaneously.

---

## 4. Client-Side Chunk Parsing Guarantee

The frontend client in [`src/content/overlay/streamingClient.js`](file:///Volumes/My%20Files/Projects/Curio/src/content/overlay/streamingClient.js) implements a stateful buffer:
- Handles arbitrary TCP chunk cuts (e.g. when an SSE event is split across two network packets).
- Buffers until double newline (`\r?\n\r?\n`) is observed.
- Extracts `event:` and parses `data:` JSON payloads cleanly.

