# roles/views.py

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiExample
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers as drf_serializers
from .models import Role
from .serializers import RoleSerializer
from permissions.models import Permission


class PermissionIdsSerializer(drf_serializers.Serializer):
    """Used only for Swagger request body documentation."""
    permission_ids = drf_serializers.ListField(
        child=drf_serializers.IntegerField(),
        help_text="List of Permission IDs"
    )


@extend_schema_view(
    list=extend_schema(summary="List all roles", tags=["Roles"]),
    create=extend_schema(
        summary="Create a role",
        tags=["Roles"],
        examples=[
            OpenApiExample(
                "Example",
                value={
                    "name": "Admin",
                    "description": "Full system access",
                    "permission_ids": [1, 2, 3]
                }
            )
        ]
    ),
    retrieve=extend_schema(summary="Get a role", tags=["Roles"]),
    update=extend_schema(summary="Update a role", tags=["Roles"]),
    partial_update=extend_schema(summary="Partially update a role", tags=["Roles"]),
    destroy=extend_schema(summary="Delete a role", tags=["Roles"]),
)
class RoleViewSet(viewsets.ModelViewSet):
    """Full CRUD for Role model + permission assignment."""
    queryset = Role.objects.prefetch_related('permissions').all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'success': True, 'message': 'Role created successfully.', 'data': serializer.data},
                status=status.HTTP_201_CREATED
            )
        return Response(
            {'success': False, 'message': 'Validation failed.', 'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'success': True, 'message': 'Role updated successfully.', 'data': serializer.data}
            )
        return Response(
            {'success': False, 'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        role_name = str(instance)
        instance.delete()
        return Response(
            {'success': True, 'message': f'Role "{role_name}" deleted.'},
            status=status.HTTP_200_OK
        )

    @extend_schema(
        summary="Assign permissions to role",
        description="Adds permissions to a role. Does **not** remove existing ones.",
        request=PermissionIdsSerializer,
        tags=["Roles"],
        examples=[
            OpenApiExample("Example", value={"permission_ids": [1, 2, 3]})
        ]
    )
    @action(detail=True, methods=['post'], url_path='assign_permissions')
    def assign_permissions(self, request, pk=None):
        role = self.get_object()
        permission_ids = request.data.get('permission_ids', [])
        if not permission_ids:
            return Response(
                {'success': False, 'message': 'permission_ids list is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        permissions = Permission.objects.filter(id__in=permission_ids)
        found_ids = set(permissions.values_list('id', flat=True))
        missing_ids = set(permission_ids) - found_ids
        if missing_ids:
            return Response(
                {'success': False, 'message': f'Permissions not found: {list(missing_ids)}'},
                status=status.HTTP_404_NOT_FOUND
            )
        role.permissions.add(*permissions)
        return Response(
            {'success': True, 'message': f'Permissions assigned to "{role.name}".', 'data': RoleSerializer(role).data}
        )

    @extend_schema(
        summary="Remove permissions from role",
        description="Removes specific permissions from a role.",
        request=PermissionIdsSerializer,
        tags=["Roles"],
        examples=[
            OpenApiExample("Example", value={"permission_ids": [1, 2]})
        ]
    )
    @action(detail=True, methods=['post'], url_path='remove_permissions')
    def remove_permissions(self, request, pk=None):
        role = self.get_object()
        permission_ids = request.data.get('permission_ids', [])
        if not permission_ids:
            return Response(
                {'success': False, 'message': 'permission_ids list is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        permissions = Permission.objects.filter(id__in=permission_ids)
        if not permissions.exists():
            return Response(
                {'success': False, 'message': 'No matching permissions found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        role.permissions.remove(*permissions)
        return Response(
            {'success': True, 'message': f'Permissions removed from "{role.name}".', 'data': RoleSerializer(role).data}
        )