# permissions/serializers.py

from rest_framework import serializers
from .models import Permission


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'name', 'codename', 'description', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    # ── Validation ────────────────────────────────────────────────

    def validate_codename(self, value):
        """
        Enforce codename rules:
        - Lowercase only
        - No spaces (use underscores)
        - Only alphanumeric + underscores
        e.g. 'can_delete_user' ✅  |  'Can Delete' ❌
        """
        value = value.strip().lower()

        if ' ' in value:
            raise serializers.ValidationError(
                "Codename must not contain spaces. Use underscores instead."
            )

        if not value.replace('_', '').isalnum():
            raise serializers.ValidationError(
                "Codename may only contain letters, numbers, and underscores."
            )

        return value

    def validate_name(self, value):
        """Strip extra whitespace from name."""
        return value.strip()