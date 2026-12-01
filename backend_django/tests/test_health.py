"""
Tests for Health Check Endpoints (/api/v1/health and /health)
"""
import pytest
from rest_framework import status

@pytest.mark.django_db
def test_health_check_endpoint(api_client):
    """Verify /api/v1/health returns the exact specified contract."""
    response = api_client.get('/api/v1/health')
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data['success'] is True
    assert data['service'] == 'Curio Django API'
    assert data['status'] == 'healthy'

@pytest.mark.django_db
def test_root_health_endpoint(api_client):
    """Verify /health returns the exact specified contract."""
    response = api_client.get('/health')
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data['success'] is True
    assert data['service'] == 'Curio Django API'
    assert data['status'] == 'healthy'

@pytest.mark.django_db
def test_health_detailed_query(api_client):
    """Verify ?detail=true returns service connectivity without exposing secrets."""
    response = api_client.get('/api/v1/health?detail=true')
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert 'services' in data
    assert data['services']['database']['status'] == 'connected'
    assert 'aiProviders' in data['services']

    # Security check: Ensure no API keys are exposed
    raw_text = response.content.decode('utf-8')
    assert 'AQ.Ab8' not in raw_text
    assert 'gsk_' not in raw_text

def test_pna_header_injection(api_client):
    """Verify Private Network Access (PNA) header is present in responses."""
    response = api_client.get('/api/v1/health')
    assert response.headers.get('Access-Control-Allow-Private-Network') == 'true'

