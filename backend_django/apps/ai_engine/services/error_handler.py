"""
Curio AI Engine — Centralized Error Normalization Handler

Normalizes diverse vendor errors (Gemini, Groq, network, timeouts, cancellations)
into standard, machine-readable Curio error objects without leaking internal
API keys, system paths, or raw stack traces.
"""
import asyncio
import logging
from typing import Any, Dict

logger = logging.getLogger('apps.ai_engine.error_handler')

def normalize_ai_error(err: Any, provider_name: str = 'ai_provider') -> Dict[str, Any]:
    """
    Map an arbitrary exception into a standardized Curio error payload:
    {
        "code": str,
        "message": str,
        "retryable": bool
    }
    """
    if isinstance(err, (asyncio.CancelledError, GeneratorExit)):
        return {
            "code": "CANCELLED",
            "message": "Generation was cancelled by the user.",
            "retryable": False,
        }

    err_str = str(err) or type(err).__name__
    err_lower = err_str.lower()
    status_code = getattr(err, 'status_code', None) or getattr(err, 'status', None)

    # 1. Authentication / Permission errors
    if (
        status_code in (401, 403)
        or "api_key" in err_lower
        or "invalid api key" in err_lower
        or "permission_denied" in err_lower
        or "unauthorized" in err_lower
        or "authentication" in err_lower
        or "api key not valid" in err_lower
    ):
        return {
            "code": "AUTHENTICATION_ERROR",
            "message": f"Invalid or missing API key for {provider_name.capitalize()}. Please verify your backend configuration.",
            "retryable": False,
        }

    # 2. Rate limiting & Quota exhaustion
    if (
        status_code == 429
        or "rate limit" in err_lower
        or "rate_limit" in err_lower
        or "quota" in err_lower
        or "resource_exhausted" in err_lower
        or "tokens per minute" in err_lower
        or "requests per minute" in err_lower
    ):
        return {
            "code": "RATE_LIMITED",
            "message": f"{provider_name.capitalize()} rate limit or quota exceeded. Please wait a moment before trying again.",
            "retryable": True,
        }

    # 3. Invalid Request / Model Not Found
    if (
        status_code == 400
        or status_code == 404
        or "invalid_argument" in err_lower
        or "model_not_found" in err_lower
        or "not found" in err_lower
        or "bad request" in err_lower
    ):
        return {
            "code": "INVALID_REQUEST",
            "message": f"{provider_name.capitalize()} rejected the request payload or the requested model is not available.",
            "retryable": False,
        }

    # 4. Timeout errors
    if (
        isinstance(err, asyncio.TimeoutError)
        or "timeout" in err_lower
        or "timed out" in err_lower
    ):
        return {
            "code": "TIMEOUT",
            "message": f"Request to {provider_name.capitalize()} timed out.",
            "retryable": True,
        }

    # 5. Service unavailable / Overloaded
    if (
        status_code in (500, 502, 503, 504)
        or "unavailable" in err_lower
        or "overloaded" in err_lower
        or "service_unavailable" in err_lower
        or "connection error" in err_lower
        or "connect error" in err_lower
    ):
        return {
            "code": "PROVIDER_UNAVAILABLE",
            "message": f"{provider_name.capitalize()} service is temporarily unavailable or overloaded. Please retry shortly.",
            "retryable": True,
        }

    # Default fallback error
    logger.warning("Unmapped error from %s: %s", provider_name, err_str)
    return {
        "code": "PROVIDER_ERROR",
        "message": f"An error occurred while communicating with {provider_name.capitalize()}.",
        "retryable": True,
    }

