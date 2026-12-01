"""
Curio Analytics — Learning Intelligence & Event Tracking Views
"""
from rest_framework import serializers, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count
from apps.accounts.authentication import HeaderUserIdAuthentication
from apps.accounts.permissions import HasValidUserIdHeader
from apps.knowledge.models import Concept, ExplorationEvent

class ExplorationEventSerializer(serializers.Serializer):
    concept_id = serializers.CharField(required=False, allow_blank=True)
    trigger_source = serializers.CharField(required=False, default='shortcut')
    mode = serializers.CharField(required=False, default='intermediate')

class AnalyticsEventView(APIView):
    """
    POST /api/v1/analytics/event
    Record an in-situ text exploration event.
    """
    authentication_classes = [HeaderUserIdAuthentication]
    permission_classes = [HasValidUserIdHeader]

    def post(self, request, *args, **kwargs):
        serializer = ExplorationEventSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "success": False,
                "error": "Invalid event payload",
                "details": serializer.errors,
            }, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        client_concept_id = data.get('concept_id')
        concept = None
        if client_concept_id:
            concept = Concept.objects.filter(user=request.user, client_id=client_concept_id).first()

        event = ExplorationEvent.objects.create(
            user=request.user,
            concept=concept,
            trigger_source=data.get('trigger_source', 'shortcut'),
            mode=data.get('mode', 'intermediate')
        )

        return Response({
            "success": True,
            "eventId": str(event.id),
        }, status=status.HTTP_201_CREATED)

class AnalyticsStatsView(APIView):
    """
    GET /api/v1/analytics/stats
    Aggregates learning metrics, mastery distribution, and concept volume for the authenticated user.
    """
    authentication_classes = [HeaderUserIdAuthentication]
    permission_classes = [HasValidUserIdHeader]

    def get(self, request, *args, **kwargs):
        user = request.user
        concepts_qs = Concept.objects.filter(user=user)

        total_concepts = concepts_qs.count()
        saved_concepts = concepts_qs.filter(is_saved=True).count()

        level_counts = dict(
            concepts_qs.values('understanding_level')
            .annotate(count=Count('id'))
            .values_list('understanding_level', 'count')
        )

        category_counts = dict(
            concepts_qs.values('category')
            .annotate(count=Count('id'))
            .values_list('category', 'count')
        )

        total_events = ExplorationEvent.objects.filter(user=user).count()

        return Response({
            "success": True,
            "data": {
                "totalConcepts": total_concepts,
                "savedConcepts": saved_concepts,
                "totalExplorationEvents": total_events,
                "understandingLevels": {
                    "need_explanation": level_counts.get('need_explanation', 0),
                    "reviewing": level_counts.get('reviewing', 0),
                    "understood": level_counts.get('understood', 0),
                },
                "categories": category_counts,
            }
        }, status=status.HTTP_200_OK)

