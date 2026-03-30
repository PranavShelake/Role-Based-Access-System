# api/views.py

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework import status
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from accounts.models import User


class CheckPermissionView(APIView):
    """
    POST /api/check-permission/

    Checks whether a specific user has a given permission
    through any of their assigned roles.

    Input:
        user_id         → ID of the user to check
        permission_code → codename of the permission (e.g. 'can_delete_user')

    Output:
        has_permission  → true / false
    """
    permission_classes = [IsAuthenticated, IsAdminUser]

    @extend_schema(
        summary="Check if a user has a permission",
        description="""
Checks whether the given user has the specified permission
through **any** of their assigned roles.

### How it works:
1. Looks up the user by `user_id`
2. Traverses all their assigned roles
3. Checks if any role contains a permission matching `permission_code`
4. Returns `true` or `false`

### Example use case:
Before showing a "Delete User" button in your frontend,
call this endpoint with `permission_code: 'can_delete_user'`
        """,
        tags=["Permission Check"],
        request={
            'application/json': {
                'type': 'object',
                'properties': {
                    'user_id': {
                        'type': 'integer',
                        'description': 'ID of the user to check',
                        'example': 1
                    },
                    'permission_code': {
                        'type': 'string',
                        'description': 'Permission codename to check',
                        'example': 'can_delete_user'
                    }
                },
                'required': ['user_id', 'permission_code']
            }
        },
        responses={
            200: {
                'type': 'object',
                'properties': {
                    'success': {'type': 'boolean'},
                    'user_id': {'type': 'integer'},
                    'user_email': {'type': 'string'},
                    'permission_code': {'type': 'string'},
                    'has_permission': {'type': 'boolean'},
                    'matched_roles': {
                        'type': 'array',
                        'items': {'type': 'string'},
                        'description': 'Roles that grant this permission'
                    }
                }
            },
            400: {'description': 'Missing or invalid fields'},
            404: {'description': 'User not found'},
        },
        examples=[
            OpenApiExample(
                "Has Permission",
                value={
                    "user_id": 1,
                    "permission_code": "can_delete_user"
                },
                request_only=True
            ),
            OpenApiExample(
                "Permission Granted Response",
                value={
                    "success": True,
                    "user_id": 1,
                    "user_email": "john@example.com",
                    "permission_code": "can_delete_user",
                    "has_permission": True,
                    "matched_roles": ["Admin", "Manager"]
                },
                response_only=True,
                status_codes=["200"]
            ),
            OpenApiExample(
                "Permission Denied Response",
                value={
                    "success": True,
                    "user_id": 2,
                    "user_email": "viewer@example.com",
                    "permission_code": "can_delete_user",
                    "has_permission": False,
                    "matched_roles": []
                },
                response_only=True,
                status_codes=["200"]
            ),
        ]
    )
    def post(self, request):
        # ── 1. Extract & Validate Input ───────────────────────────────

        user_id = request.data.get('user_id')
        permission_code = request.data.get('permission_code')

        # Check both fields are present
        errors = {}
        if not user_id:
            errors['user_id'] = 'This field is required.'
        if not permission_code:
            errors['permission_code'] = 'This field is required.'

        if errors:
            return Response(
                {
                    'success': False,
                    'message': 'Missing required fields.',
                    'errors': errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate user_id is a positive integer
        try:
            user_id = int(user_id)
            if user_id <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return Response(
                {
                    'success': False,
                    'message': 'Validation error.',
                    'errors': {
                        'user_id': 'Must be a valid positive integer.'
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # Validate permission_code format
        permission_code = str(permission_code).strip().lower()
        if not permission_code.replace('_', '').isalnum():
            return Response(
                {
                    'success': False,
                    'message': 'Validation error.',
                    'errors': {
                        'permission_code': (
                            'Must contain only letters, numbers, '
                            'and underscores.'
                        )
                    }
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # ── 2. Fetch User ─────────────────────────────────────────────

        try:
            user = User.objects.prefetch_related(
                'roles__permissions'
            ).get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {
                    'success': False,
                    'message': f'User with ID {user_id} not found.'
                },
                status=status.HTTP_404_NOT_FOUND
            )

        # ── 3. Check Permission (core RBAC logic) ─────────────────────

        has_permission = user.has_rbac_permission(permission_code)

        # ── 4. Find which roles grant this permission (bonus detail) ──

        matched_roles = []
        if has_permission:
            matched_roles = list(
                user.roles.filter(
                    permissions__codename=permission_code
                ).values_list('name', flat=True).distinct()
            )

        # ── 5. Return Response ────────────────────────────────────────

        return Response(
            {
                'success': True,
                'user_id': user.id,
                'user_email': user.email,
                'permission_code': permission_code,
                'has_permission': has_permission,
                'matched_roles': matched_roles,
            },
            status=status.HTTP_200_OK
        )