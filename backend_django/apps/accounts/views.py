"""
Curio Accounts — User Privacy, Profile & Compliance Views
"""
import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.accounts.authentication import HeaderUserIdAuthentication
from apps.knowledge.models import Concept, CurioUser

logger = logging.getLogger('apps.accounts.views')

class UserDataWipeView(APIView):
    """
    DELETE /api/v1/user/data
    DELETE /api/v1/learning/user/data

    Privacy & GDPR Compliance: Wipes all user learning concepts,
    explanations, relationships, and events associated with the authenticated user.
    """
    authentication_classes = [HeaderUserIdAuthentication]

    def delete(self, request, *args, **kwargs):
        user_id_raw = (
            request.headers.get('x-user-id') or
            request.META.get('HTTP_X_USER_ID')
        )
        if not user_id_raw or not request.user or not isinstance(request.user, CurioUser):
            return Response(
                {"success": False, "error": "Missing x-user-id header"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        user = request.user
        deleted_count, _ = Concept.objects.filter(user=user).delete()
        logger.info("Wiped %d concepts for user %s", deleted_count, user.id)

        return Response({
            "success": True,
            "message": "All personal learning data deleted from server."
        }, status=status.HTTP_200_OK)

