# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Modèle utilisateur étendu avec champs supplémentaires"""
    phone_number = models.CharField(max_length=20, blank=True, verbose_name="Numéro de téléphone")
    faculty = models.CharField(max_length=100, blank=True, verbose_name="Faculté ou département")
    profile_picture = models.ImageField(
        upload_to='profile_pics/',
        default='profile_pics/default.png',
        blank=True,
        verbose_name="Photo de profil"
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.username})"