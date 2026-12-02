# CURIO — AUTHENTICATION & ACCESS CONTROL MIGRATION

**Document Version:** 1.0.0  
**Target:** User Identity, Session Authentication & Tenant Isolation  
**Date:** November 2026  

---

## 1. Authentication Philosophy

Curio follows a **hybrid, offline-first client architecture**:
1. In the browser extension, users can explore concepts anonymously using local Chrome storage (`chrome.storage.local`).
2. When the user enables cloud sync or accesses authenticated endpoints, the extension attaches an immutable client UUID via the `x-user-id` HTTP header.
3. The backend does not require session cookies or heavy JWT exchanges for standard extension queries. Instead, it validates the UUID format and maps it to a unique `CurioUser` in PostgreSQL.

---

## 2. Express vs Django Authentication Comparison

| Capability | Legacy Express Implementation | Django DRF Implementation | Advantage in Django |
| :--- | :--- | :--- | :--- |
| **Header Extraction** | Manual check in each route: `req.headers['x-user-id']` | Pluggable DRF Authentication: `HeaderUserIdAuthentication` | Centralized, DRY, and declarative |
| **UUID Validation** | Inline check or Zod schema validation in route | Strong `uuid.UUID` coercion with `AuthenticationFailed` | Standardized 401 error envelope |
| **User Resolution** | Direct raw SQL queries with `user_id = $1` | Auto-resolution to `CurioUser` instance attached to `request.user` | Full ORM integration & typing |
| **Auto-Provisioning** | Relies on foreign key insert or client registration | Seamless `CurioUser.objects.get_or_create(id=uuid)` | Zero client onboarding latency |
| **Object-Level Permissions** | Ad-hoc SQL `WHERE user_id = $1` | Reusable DRF permission `IsOwnerUser` | Bulletproof tenant isolation |

---

## 3. Django Implementation Details

### 3.1 Authentication Backend (`apps.accounts.authentication.HeaderUserIdAuthentication`)

```python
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

        user, _ = CurioUser.objects.get_or_create(id=user_uuid)
        return (user, None)
```

### 3.2 Permission Classes (`apps.accounts.permissions`)

- **`HasValidUserIdHeader`**: Ensures the caller has presented a valid UUID and resolved to an active `CurioUser`. Rejects anonymous requests with HTTP 401/403.
- **`IsOwnerUser`**: Object-level check ensuring that a user cannot modify or delete records belonging to another UUID.

```python
class HasValidUserIdHeader(permissions.BasePermission):
    message = "Missing or invalid x-user-id authentication header."

    def has_permission(self, request, view):
        return bool(
            request.user and
            isinstance(request.user, CurioUser) and
            request.user.id
        )

class IsOwnerUser(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        owner_id = getattr(obj, 'user_id', None) or getattr(obj, 'user', None)
        if hasattr(owner_id, 'id'):
            owner_id = owner_id.id
        return str(owner_id) == str(request.user.id)
```

---

## 4. Tenant Isolation Verification

Strict data isolation was validated via automated tests in `tests/test_auth.py`:

1. **Unauthenticated Access:** Requests to `/api/v1/concepts`, `/api/v1/user/data`, and `/api/v1/settings` without the `x-user-id` header are rejected with HTTP 401 / 403.
2. **Malformed UUIDs:** Invalid strings (e.g. `not-a-valid-uuid`) are rejected immediately with HTTP 401 / 403.
3. **Cross-Tenant Leakage Prevention:**
   - Seeded `User A` with `Concept A`.
   - Seeded `User B` with `Concept B`.
   - Authenticated as `User A` and verified only `Concept A` is returned.
   - Performed `DELETE /api/v1/user/data` as `User A`:
     - Confirmed `User A` records were deleted.
     - Confirmed `User B` records remained 100% intact.

