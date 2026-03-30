# accounts/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'is_staff', 'is_active')
    search_fields = ('email', 'username')
    ordering = ('email',)
    filter_horizontal = ('roles', 'groups', 'user_permissions')

    # Add 'roles' to the default fieldsets
    fieldsets = BaseUserAdmin.fieldsets + (
        ('RBAC Roles', {'fields': ('roles',)}),
    )