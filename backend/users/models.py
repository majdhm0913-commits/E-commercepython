from django.db import models

from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission


class CustomUser(AbstractUser):
    phone = models.CharField(max_length=20, blank=True, verbose_name="Num")
    address = models.TextField(blank=True, verbose_name="Adresse")

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'

    # Redéfinition des relations pour éviter les conflits
    groups = models.ManyToManyField(
        Group,
        related_name="customuser_groups",  # Nom unique pour la relation
        related_query_name="user",        # Nom pour les requêtes de filtre
        blank=True,
        verbose_name='groups',
        help_text='The groups this user belongs to.'
    )

    user_permissions = models.ManyToManyField(
        Permission,
        related_name="customuser_permissions",
        related_query_name="user",
        blank=True,
        verbose_name='user permissions',
        help_text='Specific permissions for this user.'
    )
