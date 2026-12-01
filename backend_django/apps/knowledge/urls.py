"""
Curio Knowledge Vault — URL Routing
"""
from django.urls import path
from apps.knowledge.views import SyncView, ConceptListView, ConceptAnalysisView

app_name = 'knowledge'

urlpatterns = [
    # Top-level API endpoints
    path('sync', SyncView.as_view(), name='sync-root'),
    path('concepts', ConceptListView.as_view(), name='concepts-root'),

    # Namespaced learning routes
    path('learning/sync', SyncView.as_view(), name='learning-sync'),
    path('learning/concepts', ConceptListView.as_view(), name='learning-concepts'),
    path('learning/analyze-concept', ConceptAnalysisView.as_view(), name='learning-analyze-concept'),
]

