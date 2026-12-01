"""
Curio Knowledge Vault — DRF Serializers
Matches Express Zod schemas for synchronization, concepts retrieval, and concept analysis.
"""
from rest_framework import serializers

class ExplanationSyncSerializer(serializers.Serializer):
    title = serializers.CharField(required=False, allow_blank=True, default='')
    summary = serializers.CharField(required=False, allow_blank=True, default='')
    keyPoints = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        default=list
    )
    codeExample = serializers.DictField(required=False, allow_null=True)
    deepDive = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    mode = serializers.CharField(required=False, default='intermediate')

class RelationSyncSerializer(serializers.Serializer):
    term = serializers.CharField(min_length=1)
    relation = serializers.CharField(min_length=1)
    label = serializers.CharField(required=False, allow_blank=True, default='')

class ConceptSyncItemSerializer(serializers.Serializer):
    id = serializers.CharField(min_length=1)
    term = serializers.CharField(min_length=1, max_length=255)
    selectedText = serializers.CharField(min_length=1)
    category = serializers.CharField(required=False, default='General')
    understandingLevel = serializers.ChoiceField(
        choices=['need_explanation', 'reviewing', 'understood'],
        required=False,
        default='reviewing'
    )
    isSaved = serializers.BooleanField(required=False, default=False)
    notes = serializers.CharField(required=False, allow_blank=True, default='')
    exploreCount = serializers.IntegerField(required=False, min_value=1, default=1)
    firstExploredAt = serializers.FloatField()
    lastExploredAt = serializers.FloatField()
    sourceUrl = serializers.CharField(required=False, allow_blank=True, default='')
    sourceTitle = serializers.CharField(required=False, allow_blank=True, default='')
    explanation = ExplanationSyncSerializer(required=False)
    relatedConcepts = serializers.ListField(
        child=RelationSyncSerializer(),
        required=False,
        default=list
    )

class SyncPayloadSerializer(serializers.Serializer):
    userId = serializers.UUIDField()
    concepts = serializers.ListField(
        child=ConceptSyncItemSerializer()
    )

class ConceptResponseSerializer(serializers.Serializer):
    id = serializers.CharField(source='client_id')
    term = serializers.CharField()
    selected_text = serializers.CharField()
    category = serializers.CharField()
    understanding_level = serializers.CharField()
    is_saved = serializers.BooleanField()
    notes = serializers.CharField()
    explore_count = serializers.IntegerField()
    first_explored_at = serializers.SerializerMethodField()
    last_explored_at = serializers.SerializerMethodField()
    source_url = serializers.CharField()
    source_title = serializers.CharField()

    def get_first_explored_at(self, obj):
        if obj.first_explored_at:
            return obj.first_explored_at.timestamp() * 1000.0
        return None

    def get_last_explored_at(self, obj):
        if obj.last_explored_at:
            return obj.last_explored_at.timestamp() * 1000.0
        return None

class AnalyzeConceptRequestSerializer(serializers.Serializer):
    term = serializers.CharField(min_length=1, max_length=255)
    context = serializers.CharField(required=False, allow_blank=True, default='')
    category = serializers.CharField(required=False, allow_blank=True, default='')
    provider = serializers.CharField(required=False, allow_blank=True, default='gemini')

