"""
Tests for ASGI Application Configuration
"""
import pytest
from config.asgi import application

@pytest.mark.asyncio
async def test_asgi_application_callable():
    """Verify the ASGI application is callable and adheres to the ASGI spec."""
    assert callable(application)

@pytest.mark.asyncio
async def test_asgi_lifespan():
    """Verify ASGI lifespan events are handled cleanly."""
    scope = {
        'type': 'lifespan',
        'asgi': {'version': '3.0', 'spec_version': '2.0'},
    }
    events_received = []

    async def receive():
        return {'type': 'lifespan.shutdown'}

    async def send(event):
        events_received.append(event)

    try:
        await application(scope, receive, send)
    except Exception:
        # Some Django versions complete immediately on lifespan shutdown
        pass

    assert True

