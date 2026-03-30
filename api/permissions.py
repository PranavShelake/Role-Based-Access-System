# api/permissions.py

from rest_framework.permissions import BasePermission


class HasRBACPermission(BasePermission):
    """
    Custom DRF permission class for RBAC.

    Usage on any ViewSet or APIView:

        class MyView(APIView):
            permission_classes = [IsAuthenticated, HasRBACPermission]
            required_permission = 'can_delete_user'

    How it works:
    1. Reads `required_permission` from the view
    2. Calls user.has_rbac_permission() — the method on our User model
    3. Returns True (allow) or False (deny with 403)
    """
    message = 'You do not have the required permission to perform this action.'

    def has_permission(self, request, view):
        # Must be authenticated first
        if not request.user or not request.user.is_authenticated:
            return False

        # Superusers bypass all RBAC checks
        if request.user.is_superuser:
            return True

        # Get the required permission codename from the view
        required_permission = getattr(view, 'required_permission', None)

        # If the view doesn't define required_permission, allow access
        # (fail-open for views that don't opt in to RBAC)
        if not required_permission:
            return True

        # Core check — delegates to our model method
        return request.user.has_rbac_permission(required_permission)