from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """Perfil extendido del usuario."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True, verbose_name='Biografía')
    avatar_url = models.URLField(blank=True, verbose_name='URL de Avatar')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuario'

    def __str__(self):
        return f'Perfil de {self.user.username}'
