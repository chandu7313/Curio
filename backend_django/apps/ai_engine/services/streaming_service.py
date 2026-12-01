"""
Curio AI Engine — Streaming Service

Encapsulates Server-Sent Events (SSE) protocol framing and generation helpers
conforming to the W3C EventSource specifications.
"""
import time
from typing import Any, Dict, Optional
from apps.core.utils.sse import format_sse_event

class StreamingService:
    """
    Constructs well-formed SSE wire frames for Curio AI streaming.
    """

    @staticmethod
    def start_event(request_id: str, provider: str, model: Optional[str] = None) -> str:
        payload = {
            "requestId": request_id,
            "provider": provider,
            "model": model or None,
            "timestamp": int(time.time() * 1000),
        }
        return format_sse_event("start", payload)

    @staticmethod
    def delta_event(text: str) -> str:
        if not text:
            return ""
        return format_sse_event("delta", {"text": text})

    @staticmethod
    def done_event(
        request_id: str,
        provider: str,
        model: Optional[str] = None,
        usage: Optional[Dict[str, int]] = None,
    ) -> str:
        payload = {
            "requestId": request_id,
            "provider": provider,
            "model": model or None,
            "usage": usage or None,
            "timestamp": int(time.time() * 1000),
        }
        return format_sse_event("done", payload)

    @staticmethod
    def error_event(
        code: str = "PROVIDER_ERROR",
        message: str = "An error occurred during generation.",
        retryable: bool = True,
    ) -> str:
        payload = {
            "code": code,
            "message": message,
            "retryable": retryable,
            "timestamp": int(time.time() * 1000),
        }
        return format_sse_event("error", payload)

streaming_service = StreamingService()

