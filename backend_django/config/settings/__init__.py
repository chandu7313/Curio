"""
Curio Django Backend — Dynamic Settings Selector
Loads development or production settings according to DJANGO_ENV / ENVIRONMENT.
"""
import os

env_mode = os.getenv('DJANGO_ENV', os.getenv('ENVIRONMENT', 'development')).lower()

if env_mode == 'production':
    from .production import *
else:
    from .development import *

