"""
Tests for Django Settings Configuration
"""
from django.conf import settings
from config.settings import base

def test_settings_loaded():
    """Verify settings are loaded and apps are registered."""
    assert settings.SECRET_KEY is not None
    assert 'apps.core' in settings.INSTALLED_APPS
    assert 'apps.knowledge' in settings.INSTALLED_APPS
    assert 'apps.ai_engine' in settings.INSTALLED_APPS
    assert 'rest_framework' in settings.INSTALLED_APPS
    assert 'corsheaders' in settings.INSTALLED_APPS

def test_middleware_order():
    """Verify CORS and PNA middleware are mounted at the top of the stack."""
    assert settings.MIDDLEWARE[0] == 'corsheaders.middleware.CorsMiddleware'
    assert settings.MIDDLEWARE[1] == 'apps.core.middleware.pna.PrivateNetworkAccessMiddleware'

def test_cors_configuration():
    """Verify CORS allow all origins is set for Chrome extension tabs."""
    assert settings.CORS_ALLOW_ALL_ORIGINS is True
    assert 'x-user-id' in settings.CORS_ALLOW_HEADERS

def test_database_engine():
    """Verify default database uses the PostgreSQL backend in base settings."""
    engine = base.DATABASES['default']['ENGINE']
    assert 'postgresql' in engine
