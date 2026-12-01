"""
Curio Analytics — URL Routing
"""
from django.urls import path
from apps.analytics.views import AnalyticsEventView, AnalyticsStatsView

app_name = 'analytics'

urlpatterns = [
    path('analytics/event', AnalyticsEventView.as_view(), name='analytics-event'),
    path('analytics/stats', AnalyticsStatsView.as_view(), name='analytics-stats'),
]

