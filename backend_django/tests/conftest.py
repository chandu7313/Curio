"""
Curio Django Backend — Pytest Test Configuration & Fixtures
"""
import os
import pytest
from rest_framework.test import APIClient

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

@pytest.fixture
def api_client():
    """Provides a REST Framework API test client."""
    return APIClient()

