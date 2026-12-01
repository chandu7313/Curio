"""
Curio Accounts — Permissions & Object-Level Access Control
"""
from rest_framework import permissions
from apps.knowledge.models import CurioUser

class HasValidUserIdHeader(permissions.BasePermission):
    """
    Enforces that the request has been authenticated as a valid CurioUser.
    """
    message = "Missing or invalid x-user-id authentication header."

    def has_permission(self, request, view):
        return bool(
            request.user and
            isinstance(request.user, CurioUser) and
            request.user.id
        )

class IsOwnerUser(permissions.BasePermission):
    """
    Object-level permission ensuring users can only read/write their own records.
    """
    def has_object_permission(self, request, view, obj):
        if not request.user or not isinstance(request.user, CurioUser):
            return False

        owner_id = getattr(obj, 'user_id', None) or getattr(obj, 'user', None)
        if hasattr(owner_id, 'id'):
            owner_id = owner_id.id

        return str(owner_id) == str(request.user.id)

