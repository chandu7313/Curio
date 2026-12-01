"""
Curio AI Engine — URL Routing
"""
from django.urls import path
from apps.ai_engine.views import ExplainStreamView, FollowUpStreamView

app_name = 'ai_engine'

urlpatterns = [
    path('stream', ExplainStreamView.as_view(), name='explain-stream'),
    path('follow-up/stream', FollowUpStreamView.as_view(), name='follow-up-stream'),
]

