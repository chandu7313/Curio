"""
Curio Settings — Serializers & API Views
"""
from rest_framework import serializers, status
from rest_framework.views import APIView
from rest_framework.response import Response
from apps.accounts.authentication import HeaderUserIdAuthentication
from apps.accounts.permissions import HasValidUserIdHeader
from apps.settings_api.models import UserSettings

class UserSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSettings
        fields = [
            'default_level',
            'default_provider',
            'theme',
            'auto_sync',
            'custom_prompt_instructions',
            'preferences_json',
            'updated_at',
        ]
        read_only_fields = ['updated_at']

class UserSettingsView(APIView):
    """
    GET /api/v1/settings
    PATCH /api/v1/settings
    PUT /api/v1/settings

    Retrieve or update preferences for the authenticated client.
    """
    authentication_classes = [HeaderUserIdAuthentication]
    permission_classes = [HasValidUserIdHeader]

    def get(self, request, *args, **kwargs):
        settings_obj, _ = UserSettings.objects.get_or_create(user=request.user)
        serializer = UserSettingsSerializer(settings_obj)
        return Response({
            "success": True,
            "data": serializer.data,
        }, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        settings_obj, _ = UserSettings.objects.get_or_create(user=request.user)
        serializer = UserSettingsSerializer(settings_obj, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response({
                "success": False,
                "error": "Invalid settings payload",
                "details": serializer.errors,
            }, status=status.HTTP_400_BAD_REQUEST)

        serializer.save()
        return Response({
            "success": True,
            "data": serializer.data,
        }, status=status.HTTP_200_OK)

    def put(self, request, *args, **kwargs):
        return self.patch(request, *args, **kwargs)

