from django.db import models

# Create your models here.
# permissions/models.py

from django.db import models


class Permission(models.Model):
    """
    Represents a single atomic action in the system.
    e.g. codename='can_delete_user', name='Can Delete User'
    """
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Human-readable name, e.g. 'Can Delete User'"
    )
    codename = models.CharField(
        max_length=100,
        unique=True,
        help_text="Machine-readable key, e.g. 'can_delete_user'"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Optional: what this permission allows"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'permissions'
        ordering = ['name']
        verbose_name = 'Permission'
        verbose_name_plural = 'Permissions'

    def __str__(self):
        return f"{self.name} ({self.codename})"