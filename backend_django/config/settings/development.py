"""
Curio Django Backend — Development Settings
"""
from .base import *

DEBUG = True
ALLOWED_HOSTS = ['*']

# Additional development aids
INTERNAL_IPS = [
    '127.0.0.1',
    'localhost',
]

