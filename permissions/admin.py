# permissions/admin.py

from django.contrib import admin
from .models import Permission


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ('name', 'codename', 'created_at')
    search_fields = ('name', 'codename')
    ordering = ('name',)