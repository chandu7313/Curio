"""
Curio Django Backend — Root URL Dispatcher
Mounts core system, AI streaming, knowledge vault, user accounts, and settings routes.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('django_prometheus.urls')),
    path('', include('apps.core.urls')),
    path('api/v1/explain/', include('apps.ai_engine.urls', namespace='ai_engine')),
    path('api/v1/', include('apps.knowledge.urls', namespace='knowledge')),
    path('api/v1/', include('apps.accounts.urls', namespace='accounts')),
    path('api/v1/', include('apps.settings_api.urls', namespace='settings_api')),
    path('api/v1/', include('apps.analytics.urls', namespace='analytics')),
]
