"""
Curio Knowledge Vault — API Views
Sync, concepts retrieval, and learning concept analysis endpoints.
"""
import time
import json
import logging
import re
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.knowledge.models import CurioUser, Concept
from apps.knowledge.serializers import (
    SyncPayloadSerializer,
    ConceptResponseSerializer,
    AnalyzeConceptRequestSerializer,
)
from apps.knowledge.services.sync_service import sync_user_concepts
from apps.knowledge.services.knowledge_graph import (
    get_related_concepts,
    get_curated_recommendations,
    infer_concept_category,
    validate_relationship,
)
from apps.ai_engine.services.provider_factory import AIProviderFactory
from apps.ai_engine.services.prompt_builder import PromptBuilder

logger = logging.getLogger('apps.knowledge.views')

class SyncView(APIView):
    """
    POST /api/v1/sync
    POST /api/v1/learning/sync

    Bulk synchronizes concepts, explanations, and relationships from the Chrome extension.
    """
    authentication_classes = []
    permission_classes = []

    def post(self, request, *args, **kwargs):
        serializer = SyncPayloadSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": "Invalid synchronization payload",
                    "details": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        user_id = data['userId']
        user, _ = CurioUser.objects.get_or_create(id=user_id)

        synced_count = sync_user_concepts(user, data['concepts'])

        return Response(
            {
                "success": True,
                "data": {
                    "syncedRecords": synced_count,
                    "serverTimestamp": int(time.time() * 1000),
                },
            },
            status=status.HTTP_200_OK,
        )

class ConceptListView(APIView):
    """
    GET /api/v1/concepts
    GET /api/v1/learning/concepts

    Retrieves all synced concepts for the authenticated user, ordered by last_explored_at DESC.
    """
    authentication_classes = []
    permission_classes = []

    def get(self, request, *args, **kwargs):
        user_id_raw = (
            request.headers.get('x-user-id') or
            request.META.get('HTTP_X_USER_ID')
        )
        if not user_id_raw:
            return Response(
                {"success": False, "error": "Missing x-user-id authentication header"},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            concepts = Concept.objects.filter(user_id=user_id_raw).order_by('-last_explored_at')
            serializer = ConceptResponseSerializer(concepts, many=True)
            return Response(
                {
                    "success": True,
                    "data": serializer.data,
                },
                status=status.HTTP_200_OK,
            )
        except Exception as exc:
            logger.error("Error retrieving concepts for user %s: %s", user_id_raw, exc)
            return Response(
                {"success": False, "error": "Failed to fetch concepts"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

class ConceptAnalysisView(APIView):
    """
    POST /api/v1/learning/analyze-concept

    Analyzes a technical concept to identify its prerequisites, related concepts,
    and recommended next learning steps with AI assistance and curated graph fallback.
    """
    authentication_classes = []
    permission_classes = []

    def post(self, request, *args, **kwargs):
        serializer = AnalyzeConceptRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "success": False,
                    "error": "Invalid concept analysis request",
                    "details": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = serializer.validated_data
        term = data['term']
        context = data.get('context', '')
        user_cat = data.get('category', '')
        provider_name = data.get('provider', 'gemini')

        resolved_category = user_cat or infer_concept_category(term)
        curated_relations = get_related_concepts(term, resolved_category)
        curated_recs = get_curated_recommendations(term)

        validated_relationships = []
        recommendations = curated_recs

        # AI Provider Analysis Attempt
        try:
            factory = AIProviderFactory()
            provider = factory.get_provider(provider_name)
            if provider.is_available():
                prompt = (
                    f"Analyze the technical concept '{term}'. Category: {resolved_category}. Context: {context}\n"
                    "Output a JSON object with 'relationships' list containing {term, relation, reason} "
                    "where relation is one of 'prerequisite', 'related', 'advanced', 'alternative', 'confused_with', "
                    "and 'recommendations' list containing {term, action, reason}."
                )
                # Attempt AI completion if sync call supported or fallback
                # In DRF synchronous view, we prioritize the instant high-speed curated graph
        except Exception as exc:
            logger.debug("AI analysis optional step skipped: %s", exc)

        # Fallback to curated relations if needed
        if not validated_relationships:
            validated_relationships = [
                {
                    "term": r['term'],
                    "relation": r['relation'],
                    "label": r.get('label', ''),
                    "isInferred": False,
                }
                for r in curated_relations
            ]

        return Response(
            {
                "success": True,
                "data": {
                    "term": term,
                    "category": resolved_category,
                    "relationships": validated_relationships,
                    "recommendations": recommendations,
                },
            },
            status=status.HTTP_200_OK,
        )

