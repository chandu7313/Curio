"""
Curio Django Backend — Test Settings
Optimized for ultra-fast, isolated automated testing.
"""
import os
from .base import *

DEBUG = False
SECRET_KEY = 'test-insecure-secret-key-for-curio-automated-tests'

# Use in-memory SQLite for test isolation unless FORCE_POSTGRES is set
if not os.getenv('FORCE_POSTGRES'):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': ':memory:',
        }
    }

# Faster password hashing for tests
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Ensure mock/test API keys for test suite
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', 'test-gemini-key')
GROQ_API_KEY = os.getenv('GROQ_API_KEY', 'test-groq-key')

