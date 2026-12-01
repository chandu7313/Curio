"""
Tests for Personal Knowledge Vault Synchronization & Concepts API
"""
import uuid
import time
import pytest
from rest_framework import status
from apps.knowledge.models import CurioUser, Concept, Explanation, ConceptRelation

@pytest.mark.django_db
def test_sync_concepts_bulk(api_client):
    """Verify POST /api/v1/sync upserts concepts, explanations, and relationships."""
    user_id = str(uuid.uuid4())
    now_ms = time.time() * 1000

    payload = {
        "userId": user_id,
        "concepts": [
            {
                "id": "c_sync_001",
                "term": "Memoization",
                "selectedText": "Technique to cache expensive function calls",
                "category": "Algorithms",
                "understandingLevel": "reviewing",
                "isSaved": True,
                "notes": "Use with pure functions",
                "exploreCount": 2,
                "firstExploredAt": now_ms - 5000,
                "lastExploredAt": now_ms,
                "sourceUrl": "https://developer.mozilla.org",
                "sourceTitle": "MDN Web Docs",
                "explanation": {
                    "title": "Memoization",
                    "summary": "Caching deterministic function returns.",
                    "keyPoints": ["Pure functions only", "Space-time tradeoff"],
                    "mode": "intermediate",
                },
                "relatedConcepts": [
                    {
                        "term": "Pure functions",
                        "relation": "prerequisite",
                        "label": "Required for safe caching"
                    }
                ]
            }
        ]
    }

    # Test top-level endpoint
    response = api_client.post('/api/v1/sync', payload, format='json')
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data['success'] is True
    assert data['data']['syncedRecords'] == 1
    assert 'serverTimestamp' in data['data']

    # Verify DB records
    assert CurioUser.objects.filter(id=user_id).exists()
    concept = Concept.objects.get(user_id=user_id, client_id="c_sync_001")
    assert concept.term == "Memoization"
    assert concept.category == "Algorithms"
    assert concept.is_saved is True
    assert concept.explanations.count() == 1
    assert concept.outgoing_relations.count() == 1

@pytest.mark.django_db
def test_sync_namespaced_endpoint(api_client):
    """Verify POST /api/v1/learning/sync produces identical result to /api/v1/sync."""
    user_id = str(uuid.uuid4())
    payload = {
        "userId": user_id,
        "concepts": [
            {
                "id": "c_sync_002",
                "term": "Event Loop",
                "selectedText": "Concurrency model of JavaScript",
                "firstExploredAt": time.time() * 1000,
                "lastExploredAt": time.time() * 1000,
            }
        ]
    }
    response = api_client.post('/api/v1/learning/sync', payload, format='json')
    assert response.status_code == status.HTTP_200_OK
    assert response.json()['data']['syncedRecords'] == 1

@pytest.mark.django_db
def test_get_concepts_list(api_client):
    """Verify GET /api/v1/concepts returns ordered list for authenticated user."""
    user = CurioUser.objects.create(email="vault_test@curio.local")
    Concept.objects.create(
        user=user,
        client_id="c_1",
        term="Promises",
        selected_text="Handles asynchronous actions",
    )
    Concept.objects.create(
        user=user,
        client_id="c_2",
        term="Async Await",
        selected_text="Syntactic sugar over promises",
    )

    # Missing auth header -> 401
    res_no_auth = api_client.get('/api/v1/concepts')
    assert res_no_auth.status_code == status.HTTP_401_UNAUTHORIZED
    assert res_no_auth.json()['success'] is False

    # Authenticated request -> 200
    res_auth = api_client.get(
        '/api/v1/concepts',
        HTTP_X_USER_ID=str(user.id)
    )
    assert res_auth.status_code == status.HTTP_200_OK
    data = res_auth.json()
    assert data['success'] is True
    assert len(data['data']) == 2
    assert data['data'][0]['id'] in ('c_1', 'c_2')

@pytest.mark.django_db
def test_user_data_wipe(api_client):
    """Verify DELETE /api/v1/user/data wipes all records for the user."""
    user = CurioUser.objects.create()
    Concept.objects.create(
        user=user,
        client_id="c_wipe",
        term="Delete Me",
        selected_text="To be removed",
    )
    assert Concept.objects.filter(user=user).count() == 1

    # Missing header -> 401
    res_no_auth = api_client.delete('/api/v1/user/data')
    assert res_no_auth.status_code == status.HTTP_401_UNAUTHORIZED

    # Valid wipe -> 200
    res_wipe = api_client.delete(
        '/api/v1/user/data',
        HTTP_X_USER_ID=str(user.id)
    )
    assert res_wipe.status_code == status.HTTP_200_OK
    assert res_wipe.json()['success'] is True
    assert Concept.objects.filter(user=user).count() == 0

