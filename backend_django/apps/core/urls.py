from django.urls import path
from .views import HealthCheckView

app_name = 'core'

urlpatterns = [
    path('api/v1/health', HealthCheckView.as_view(), name='api-health'),
    path('health', HealthCheckView.as_view(), name='root-health'),
]

