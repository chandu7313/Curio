"""
Curio AI Engine — DRF Request Serializers
Validates incoming explanation and follow-up streaming request payloads.
"""
from rest_framework import serializers

class ExplainStreamSerializer(serializers.Serializer):
    """
    Validates POST /api/v1/explain/stream
    """
    selectedText = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        min_length=1,
        max_length=15000,
        error_messages={
            "required": "selectedText is required",
            "blank": "selectedText cannot be empty",
        }
    )
    surroundingContext = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=10000,
        default="",
    )
    surroundingSentence = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=2000,
        default="",
    )
    pageTitle = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=500,
        default="",
    )
    pageUrl = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=2000,
        default="",
    )
    contentType = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        default="general_text",
    )
    selectionType = serializers.ChoiceField(
        choices=['word', 'sentence', 'paragraph', 'multi_paragraph', 'code', 'math'],
        required=False,
        default="word",
    )
    explanationLevel = serializers.ChoiceField(
        choices=['beginner', 'intermediate', 'advanced', 'simple'],
        required=False,
        default="simple",
    )
    provider = serializers.ChoiceField(
        choices=['gemini', 'groq'],
        required=False,
        allow_null=True,
    )
    model = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        default="",
    )

    def validate_explanationLevel(self, value: str) -> str:
        if value in ('simple', 'beginner'):
            return 'simple'
        return value

class ConversationTurnSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=['user', 'assistant', 'model'])
    content = serializers.CharField(max_length=6000, allow_blank=True)

class FollowUpStreamSerializer(serializers.Serializer):
    """
    Validates POST /api/v1/explain/follow-up/stream
    """
    sessionId = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=120,
        default="",
    )
    selectedText = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        min_length=1,
        max_length=15000,
        error_messages={
            "required": "selectedText is required",
            "blank": "selectedText cannot be empty",
        }
    )
    surroundingContext = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=10000,
        default="",
    )
    previousExplanation = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=15000,
        default="",
    )
    summary = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=3000,
        default="",
    )
    conversationHistory = serializers.ListField(
        child=ConversationTurnSerializer(),
        required=False,
        default=list,
        max_length=10,
    )
    question = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        min_length=1,
        max_length=2000,
        error_messages={
            "required": "question is required",
            "blank": "question cannot be empty",
        }
    )
    explanationLevel = serializers.ChoiceField(
        choices=['beginner', 'intermediate', 'advanced', 'simple'],
        required=False,
        default="simple",
    )
    provider = serializers.ChoiceField(
        choices=['gemini', 'groq'],
        required=False,
        allow_null=True,
    )
    model = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=100,
        default="",
    )

    def validate_explanationLevel(self, value: str) -> str:
        if value == 'simple':
            return 'beginner'
        return value

