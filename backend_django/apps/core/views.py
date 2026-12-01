"""
Curio Core — System Health Endpoints
"""
import logging
from django.db import connection
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('apps.core.views')

class HealthCheckView(APIView):
    """
    Health check endpoint for system readiness, database ping, and provider verification.
    Mounted at:
      - /api/v1/health
      - /health
    """
    authentication_classes = []
    permission_classes = []

    def get(self, request, *args, **kwargs):
        db_healthy = True
        db_error = None

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1;")
                cursor.fetchone()
        except Exception as exc:
            db_healthy = False
            db_error = "Database ping failed."
            logger.warning("Health check DB failure: %s", exc)

        # Check provider configuration readiness without leaking credentials
        gemini_ready = bool(getattr(settings, 'GEMINI_API_KEY', ''))
        groq_ready = bool(getattr(settings, 'GROQ_API_KEY', ''))
        ai_healthy = gemini_ready or groq_ready

        payload = {
            "success": db_healthy,
            "service": "Curio Django API",
            "status": "healthy" if (db_healthy and ai_healthy) else ("degraded" if db_healthy else "unhealthy"),
        }

        # Optional detail query param: ?detail=true provides non-sensitive service statuses
        if request.query_params.get('detail') == 'true':
            payload["services"] = {
                "database": {
                    "status": "connected" if db_healthy else "disconnected",
                    **({"error": db_error} if db_error else {})
                },
                "aiProviders": {
                    "defaultProvider": getattr(settings, 'DEFAULT_AI_PROVIDER', 'gemini'),
                    "geminiConfigured": gemini_ready,
                    "groqConfigured": groq_ready,
                }
            }

        http_status = status.HTTP_200_OK if db_healthy else status.HTTP_503_SERVICE_UNAVAILABLE
        return Response(payload, status=http_status)

