"""
Curio Settings — URL Routing
"""
from django.urls import path
from apps.settings_api.views import UserSettingsView

app_name = 'settings_api'

urlpatterns = [
    path('settings', UserSettingsView.as_view(), name='user-settings'),
]

