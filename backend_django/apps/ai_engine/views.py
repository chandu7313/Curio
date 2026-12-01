"""
Curio AI Engine — Asynchronous Streaming Views

Exposes endpoints for real-time progressive streaming explanations
and conversational follow-up questions over Server-Sent Events (SSE).
Natively implements Django async views for ASGI execution without thread blocking.
"""
import json
import logging
from django.http import StreamingHttpResponse, JsonResponse
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from apps.ai_engine.serializers import ExplainStreamSerializer, FollowUpStreamSerializer
from apps.ai_engine.services.explanation_service import explanation_service

logger = logging.getLogger('apps.ai_engine.views')

def set_sse_headers(response: StreamingHttpResponse) -> StreamingHttpResponse:
    """Apply standard headers preventing proxy buffering and caching for SSE."""
    response['Content-Type'] = 'text/event-stream; charset=utf-8'
    response['Cache-Control'] = 'no-cache, no-transform'
    response['Connection'] = 'keep-alive'
    response['X-Accel-Buffering'] = 'no'
    return response

def parse_request_json(request) -> dict:
    """Safely extracts JSON payload from request body."""
    if hasattr(request, 'data') and isinstance(request.data, dict):
        return request.data

    try:
        body_text = request.body.decode('utf-8') if hasattr(request, 'body') else ''
        return json.loads(body_text) if body_text else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}

@method_decorator(csrf_exempt, name='dispatch')
class ExplainStreamView(View):
    """
    POST /api/v1/explain/stream
    Progressive real-time streaming explanation via Server-Sent Events.
    """

    async def post(self, request, *args, **kwargs):
        payload = parse_request_json(request)
        serializer = ExplainStreamSerializer(data=payload)
        if not serializer.is_valid():
            details = [
                {"field": field, "message": errors[0]}
                for field, errors in serializer.errors.items()
            ]
            return JsonResponse(
                {
                    "success": False,
                    "error": "Validation failed",
                    "details": details,
                },
                status=400,
            )

        validated_data = serializer.validated_data
        event_stream = explanation_service.stream_explanation(validated_data)

        response = StreamingHttpResponse(
            event_stream,
            content_type='text/event-stream; charset=utf-8',
        )
        return set_sse_headers(response)

@method_decorator(csrf_exempt, name='dispatch')
class FollowUpStreamView(View):
    """
    POST /api/v1/explain/follow-up/stream
    Progressive follow-up conversational question stream via Server-Sent Events.
    """

    async def post(self, request, *args, **kwargs):
        payload = parse_request_json(request)
        serializer = FollowUpStreamSerializer(data=payload)
        if not serializer.is_valid():
            details = [
                {"field": field, "message": errors[0]}
                for field, errors in serializer.errors.items()
            ]
            return JsonResponse(
                {
                    "success": False,
                    "error": "Validation failed",
                    "details": details,
                },
                status=400,
            )

        validated_data = serializer.validated_data
        event_stream = explanation_service.stream_follow_up(validated_data)

        response = StreamingHttpResponse(
            event_stream,
            content_type='text/event-stream; charset=utf-8',
        )
        return set_sse_headers(response)
