# accounts/views.py

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiExample
from rest_framework import serializers as drf_serializers
from .models import User
from .serializers import (
    UserRegistrationSerializer,
    UserProfileSerializer,
    UserRoleAssignSerializer
)


class RoleIdsSerializer(drf_serializers.Serializer):
    """Used only for Swagger request body documentation."""
    role_ids = drf_serializers.ListField(
        child=drf_serializers.IntegerField(),
        help_text="List of Role IDs to assign"
    )


@extend_schema_view(
    list=extend_schema(summary="List all users", tags=["Users"]),
    retrieve=extend_schema(summary="Get a user profile", tags=["Users"]),
)
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.prefetch_related('roles').all()
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get_serializer_class(self):
        if self.action == 'register':
            return UserRegistrationSerializer
        if self.action == 'assign_roles':
            return UserRoleAssignSerializer
        return UserProfileSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = UserProfileSerializer(queryset, many=True)
        return Response({'success': True, 'count': queryset.count(), 'data': serializer.data})

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = UserProfileSerializer(instance)
        return Response({'success': True, 'data': serializer.data})

    @extend_schema(
        summary="Register a new user",
        description="Public endpoint. No authentication required.",
        request=UserRegistrationSerializer,
        tags=["Auth"],
        examples=[
            OpenApiExample(
                "Example",
                value={
                    "username": "john_doe",
                    "email": "john@example.com",
                    "password": "StrongPass@123",
                    "confirm_password": "StrongPass@123"
                }
            )
        ]
    )
    @action(detail=False, methods=['post'], url_path='register', permission_classes=[AllowAny])
    def register(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {'success': True, 'message': 'User registered successfully.', 'data': UserProfileSerializer(user).data},
                status=status.HTTP_201_CREATED
            )
        return Response(
            {'success': False, 'message': 'Registration failed.', 'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )

    @extend_schema(
        summary="Get my profile",
        description="Returns the currently authenticated user's profile with roles.",
        tags=["Auth"]
    )
    @action(detail=False, methods=['get'], url_path='my_profile', permission_classes=[IsAuthenticated])
    def my_profile(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response({'success': True, 'data': serializer.data})

    @extend_schema(
        summary="Assign roles to a user",
        description="Replaces all current roles with the provided role list.",
        request=RoleIdsSerializer,
        tags=["Users"],
        examples=[
            OpenApiExample("Example", value={"role_ids": [1, 2]})
        ]
    )
    @action(detail=True, methods=['post'], url_path='assign_roles', permission_classes=[IsAuthenticated, IsAdminUser])
    def assign_roles(self, request, pk=None):
        user = self.get_object()
        serializer = UserRoleAssignSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {'success': True, 'message': f'Roles assigned to "{user.email}".', 'data': UserProfileSerializer(user).data}
            )
        return Response({'success': False, 'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)