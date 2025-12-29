from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    class Roles(models.TextChoices):
        EMPLOYER = 'EMPLOYER'
        CANDIDATE = 'CANDIDATE'

    role = models.CharField(max_length=10, choices=Roles.choices)
