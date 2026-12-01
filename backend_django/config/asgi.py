"""
Curio Django Backend — ASGI Entrypoint
Used by Uvicorn for asynchronous requests, AI SDK streaming, and long-lived SSE connections.
"""
import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

application = get_asgi_application()

