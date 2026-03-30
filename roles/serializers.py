# roles/serializers.py

from rest_framework import serializers
from .models import Role
from permissions.models import Permission
from permissions.serializers import PermissionSerializer


class RoleMinimalSerializer(serializers.ModelSerializer):
    """
    Lightweight serializer — used when nesting roles inside UserSerializer.
    Avoids deeply nested payloads.
    """
    class Meta:
        model = Role
        fields = ['id', 'name']


class RoleSerializer(serializers.ModelSerializer):
    """
    Full serializer for Role CRUD.

    READ  → returns full nested permissions (id, name, codename)
    WRITE → accepts a list of permission IDs to assign
    """

    # On READ: return full permission objects (nested)
    permissions = PermissionSerializer(many=True, read_only=True)

    # On WRITE: accept list of permission IDs
    permission_ids = serializers.PrimaryKeyRelatedField(
        queryset=Permission.objects.all(),
        many=True,
        write_only=True,
        required=False,  # Optional — a role can be created with no permissions
        source='permissions'
    )

    class Meta:
        model = Role
        fields = [
            'id', 'name', 'description',
            'permissions',      # read
            'permission_ids',   # write
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    # ── Validation ────────────────────────────────────────────────

    def validate_name(self, value):
        """Normalize role name to title case. e.g. 'admin' → 'Admin'"""
        return value.strip().title()

    # ── Create & Update ───────────────────────────────────────────

    def create(self, validated_data):
        """
        Pop permissions before creating the Role instance,
        then assign via .set() — correct way to handle M2M on create.
        """
        permissions = validated_data.pop('permissions', [])
        role = Role.objects.create(**validated_data)
        role.permissions.set(permissions)
        return role

    def update(self, instance, validated_data):
        """
        On update, only replace permissions if permission_ids was
        explicitly provided in the request body. This avoids
        accidentally wiping permissions on a PATCH request.
        """
        permissions = validated_data.pop('permissions', None)

        # Update scalar fields
        instance.name = validated_data.get('name', instance.name)
        instance.description = validated_data.get('description', instance.description)
        instance.save()

        # Only update permissions if explicitly sent
        if permissions is not None:
            instance.permissions.set(permissions)

        return instance