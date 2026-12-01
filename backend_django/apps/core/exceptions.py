"""
Curio Core — Consistent Exception Handling Strategy
"""
import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('apps.core.exceptions')

def custom_exception_handler(exc, context):
    """
    Returns a unified JSON error envelope conforming to Curio API contracts:
    {
        "success": False,
        "error": "Human readable message",
        "code": "ERROR_CODE",
        "details": [...]
    }
    """
    response = exception_handler(exc, context)

    if response is not None:
        error_details = []
        if isinstance(response.data, dict):
            for key, val in response.data.items():
                msg = val[0] if isinstance(val, list) and val else str(val)
                error_details.append({"field": key, "message": msg})
            error_message = error_details[0]["message"] if error_details else "Request validation failed."
        elif isinstance(response.data, list):
            error_message = response.data[0] if response.data else "Validation error."
            error_details = response.data
        else:
            error_message = str(response.data)

        custom_data = {
            "success": False,
            "error": error_message,
            "code": "VALIDATION_ERROR" if response.status_code == 400 else "API_ERROR",
            "details": error_details,
        }
        response.data = custom_data
        return response

    # Unhandled 500 error
    logger.exception("Unhandled server exception: %s", exc)
    return Response(
        {
            "success": False,
            "error": "An internal server error occurred.",
            "code": "INTERNAL_SERVER_ERROR",
            "details": [],
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )

