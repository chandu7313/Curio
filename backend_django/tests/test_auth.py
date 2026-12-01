"""
Tests for Header-Based User Authentication & Tenant Data Isolation
"""
import uuid
import pytest
from rest_framework import status
from apps.knowledge.models import CurioUser, Concept

@pytest.mark.django_db
def test_unauthenticated_request_rejected(api_client):
    """Verify endpoints requiring authentication reject missing or blank headers."""
    endpoints = [
        ('GET', '/api/v1/concepts'),
        ('DELETE', '/api/v1/user/data'),
        ('GET', '/api/v1/settings'),
    ]
    for method, path in endpoints:
        if method == 'GET':
            res = api_client.get(path)
        else:
            res = api_client.delete(path)
        assert res.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)
        data = res.json()
        assert data.get('success') is False or 'detail' in data

@pytest.mark.django_db
def test_invalid_uuid_rejected(api_client):
    """Verify malformed x-user-id strings are rejected."""
    res = api_client.get(
        '/api/v1/settings',
        HTTP_X_USER_ID="not-a-valid-uuid"
    )
    assert res.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)

@pytest.mark.django_db
def test_user_data_isolation(api_client):
    """Verify strict tenant isolation: User A cannot see or delete User B's data."""
    user_a = CurioUser.objects.create(email="user_a@curio.local")
    user_b = CurioUser.objects.create(email="user_b@curio.local")

    # User A has concept A
    Concept.objects.create(
        user=user_a,
        client_id="c_a",
        term="Concept A",
        selected_text="Text A",
    )

    # User B has concept B
    Concept.objects.create(
        user=user_b,
        client_id="c_b",
        term="Concept B",
        selected_text="Text B",
    )

    # User A requests concepts
    res_a = api_client.get('/api/v1/concepts', HTTP_X_USER_ID=str(user_a.id))
    assert res_a.status_code == status.HTTP_200_OK
    concepts_a = res_a.json()['data']
    assert len(concepts_a) == 1
    assert concepts_a[0]['id'] == 'c_a'

    # User B requests concepts
    res_b = api_client.get('/api/v1/concepts', HTTP_X_USER_ID=str(user_b.id))
    assert res_b.status_code == status.HTTP_200_OK
    concepts_b = res_b.json()['data']
    assert len(concepts_b) == 1
    assert concepts_b[0]['id'] == 'c_b'

    # User A wipes their data
    res_del_a = api_client.delete('/api/v1/user/data', HTTP_X_USER_ID=str(user_a.id))
    assert res_del_a.status_code == status.HTTP_200_OK

    # User A has 0 concepts; User B still has 1 concept intact
    assert Concept.objects.filter(user=user_a).count() == 0
    assert Concept.objects.filter(user=user_b).count() == 1
