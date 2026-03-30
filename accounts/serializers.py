# accounts/serializers.py

from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from .models import User
from roles.models import Role
from roles.serializers import RoleMinimalSerializer


class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Used for POST /auth/register/
    Handles password hashing and confirmation check.
    """
    password = serializers.CharField(
        write_only=True,
        min_length=8,
        style={'input_type': 'password'}
    )
    confirm_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'confirm_password']
        read_only_fields = ['id']

    # ── Validation ────────────────────────────────────────────────

    def validate_email(self, value):
        """Normalize email to lowercase."""
        return value.strip().lower()

    def validate(self, data):
        """Cross-field validation: passwords must match."""
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({
                'confirm_password': "Passwords do not match."
            })

        # Run Django's built-in password strength validators
        try:
            validate_password(data['password'])
        except DjangoValidationError as e:
            raise serializers.ValidationError({'password': list(e.messages)})

        return data

    def create(self, validated_data):
        """
        Remove confirm_password before saving.
        Use create_user() — it handles password hashing.
        Never use User.objects.create() directly for auth users.
        """
        validated_data.pop('confirm_password')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
        )
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Read-only serializer for user profile.
    Returns nested roles (minimal) for easy frontend consumption.
    """
    roles = RoleMinimalSerializer(many=True, read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email',
            'is_active', 'is_staff',
            'roles',
            'created_at', 'updated_at'
        ]
        read_only_fields = fields


class UserRoleAssignSerializer(serializers.ModelSerializer):
    """
    Used specifically for assigning/replacing roles on a user.
    Accepts a list of role IDs.
    """
    role_ids = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(),
        many=True,
        source='roles',
        help_text="List of Role IDs to assign to the user"
    )

    class Meta:
        model = User
        fields = ['id', 'email', 'role_ids']
        read_only_fields = ['id', 'email']

    def validate_role_ids(self, value):
        """Ensure at least one role is being assigned."""
        if not value:
            raise serializers.ValidationError(
                "At least one role must be assigned."
            )
        return value

    def update(self, instance, validated_data):
        """Replace the user's current roles with the new set."""
        roles = validated_data.pop('roles', None)
        if roles is not None:
            instance.roles.set(roles)
        instance.save()
        return instance