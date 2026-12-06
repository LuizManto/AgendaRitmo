from django.db import models
from django.contrib.auth.models import AbstractUser
from .managers import UsuarioManager

class Usuario(AbstractUser):
    username = None
    email = models.EmailField(max_length=255, unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UsuarioManager()
