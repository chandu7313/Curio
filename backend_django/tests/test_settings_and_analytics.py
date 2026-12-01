"""
Tests for Settings and Analytics APIs
"""
import uuid
import pytest
from rest_framework import status
from apps.knowledge.models import CurioUser, Concept
from apps.settings_api.models import UserSettings

@pytest.mark.django_db
def test_user_settings_get_and_patch(api_client):
    """Verify GET and PATCH /api/v1/settings."""
    user = CurioUser.objects.create()
    uid = str(user.id)

    # 1. GET defaults
    res = api_client.get('/api/v1/settings', HTTP_X_USER_ID=uid)
    assert res.status_code == status.HTTP_200_OK
    data = res.json()['data']
    assert data['default_level'] == 'intermediate'
    assert data['default_provider'] == 'gemini'

    # 2. PATCH update
    patch_payload = {
        'default_level': 'advanced',
        'default_provider': 'groq',
        'theme': 'dark',
    }
    patch_res = api_client.patch('/api/v1/settings', patch_payload, format='json', HTTP_X_USER_ID=uid)
    assert patch_res.status_code == status.HTTP_200_OK
    updated_data = patch_res.json()['data']
    assert updated_data['default_level'] == 'advanced'
    assert updated_data['default_provider'] == 'groq'
    assert updated_data['theme'] == 'dark'

@pytest.mark.django_db
def test_analytics_event_and_stats(api_client):
    """Verify POST /api/v1/analytics/event and GET /api/v1/analytics/stats."""
    user = CurioUser.objects.create()
    uid = str(user.id)

    concept = Concept.objects.create(
        user=user,
        client_id="c_event_1",
        term="Idempotency",
        selected_text="Property of operations that can be applied multiple times.",
        category="Architecture",
        understanding_level="understood",
        is_saved=True,
    )

    # 1. Log exploration event
    event_payload = {
        'concept_id': 'c_event_1',
        'trigger_source': 'shortcut',
        'mode': 'advanced',
    }
    event_res = api_client.post('/api/v1/analytics/event', event_payload, format='json', HTTP_X_USER_ID=uid)
    assert event_res.status_code == status.HTTP_201_CREATED
    assert 'eventId' in event_res.json()

    # 2. Query stats
    stats_res = api_client.get('/api/v1/analytics/stats', HTTP_X_USER_ID=uid)
    assert stats_res.status_code == status.HTTP_200_OK
    stats_data = stats_res.json()['data']
    assert stats_data['totalConcepts'] == 1
    assert stats_data['savedConcepts'] == 1
    assert stats_data['totalExplorationEvents'] == 1
    assert stats_data['understandingLevels']['understood'] == 1
    assert stats_data['categories']['Architecture'] == 1

