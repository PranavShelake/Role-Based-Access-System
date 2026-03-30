# roles/models.py

from django.db import models
from permissions.models import Permission


class Role(models.Model):
    """
    A named collection of Permissions.
    e.g. Role 'Admin' has permissions ['can_delete_user', 'can_edit_post']
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="e.g. 'Admin', 'Editor', 'Viewer'"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="What this role is meant for"
    )
    permissions = models.ManyToManyField(
        Permission,
        blank=True,
        related_name='roles',
        help_text="Permissions granted to this role"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'roles'
        ordering = ['name']
        verbose_name = 'Role'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.name