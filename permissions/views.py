# permissions/views.py

from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiExample
from .models import Permission
from .serializers import PermissionSerializer


@extend_schema_view(
    list=extend_schema(
        summary="List all permissions",
        description="Returns a list of all permissions in the system.",
        tags=["Permissions"],
    ),
    create=extend_schema(
        summary="Create a permission",
        description="Creates a new atomic permission with a unique codename.",
        tags=["Permissions"],
        examples=[
            OpenApiExample(
                "Example",
                value={
                    "name": "Can Delete User",
                    "codename": "can_delete_user",
                    "description": "Allows deleting a user account"
                }
            )
        ]
    ),
    retrieve=extend_schema(
        summary="Get a permission",
        tags=["Permissions"]
    ),
    update=extend_schema(
        summary="Update a permission",
        tags=["Permissions"]
    ),
    partial_update=extend_schema(
        summary="Partially update a permission",
        tags=["Permissions"]
    ),
    destroy=extend_schema(
        summary="Delete a permission",
        tags=["Permissions"]
    ),
)
class PermissionViewSet(viewsets.ModelViewSet):
    """Full CRUD for Permission model."""
    queryset = Permission.objects.all().order_by('name')
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated, IsAdminUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'success': True, 'message': 'Permission created successfully.', 'data': serializer.data},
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
                {'success': True, 'message': 'Permission updated successfully.', 'data': serializer.data}
            )
        return Response(
            {'success': False, 'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        permission_name = str(instance)
        instance.delete()
        return Response(
            {'success': True, 'message': f'Permission "{permission_name}" deleted.'},
            status=status.HTTP_200_OK
        )