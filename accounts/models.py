# accounts/models.py

from django.contrib.auth.models import AbstractUser
from django.db import models
from roles.models import Role


class User(AbstractUser):
    """
    Custom User model. Extends AbstractUser so we keep all
    built-in auth fields (username, password, email, etc.)
    and add our RBAC role assignment on top.
    """
    email = models.EmailField(
        unique=True,
        help_text="Used as the primary contact identifier"
    )
    roles = models.ManyToManyField(
        Role,
        blank=True,
        related_name='users',
        help_text="Roles assigned to this user"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Use email as the login identifier instead of username
    USERNAME_FIELD = 'email'

    # username is still required (AbstractUser requires it),
    # but we remove email from REQUIRED_FIELDS to avoid duplication
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email

    def has_rbac_permission(self, permission_codename: str) -> bool:
        """
        Core RBAC logic lives here on the model.
        Checks if this user has the given permission
        through any of their assigned roles.
        """
        return self.roles.filter(
            permissions__codename=permission_codename
        ).exists()