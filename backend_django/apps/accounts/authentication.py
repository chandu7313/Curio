"""
Curio Accounts — Header-Based User Authentication
Extracts and validates x-user-id header matching Curio's Chrome Extension UUID protocol.
"""
import uuid
from rest_framework import authentication, exceptions
from apps.knowledge.models import CurioUser

class HeaderUserIdAuthentication(authentication.BaseAuthentication):
    """
    Authenticates requests using the 'x-user-id' HTTP header.
    Resolves the UUID to an existing or auto-provisioned CurioUser instance.
    """

    def authenticate(self, request):
        user_id_raw = (
            request.headers.get('x-user-id') or
            request.META.get('HTTP_X_USER_ID')
        )

        if not user_id_raw:
            return None

        try:
            user_uuid = uuid.UUID(str(user_id_raw).strip())
        except (ValueError, AttributeError, TypeError):
            raise exceptions.AuthenticationFailed('Invalid x-user-id header: must be a valid UUID.')

        # Resolve or auto-provision CurioUser for this client device
        user, _ = CurioUser.objects.get_or_create(id=user_uuid)
        return (user, None)

