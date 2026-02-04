from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # Use email as unique identifier for register/login (we'll still keep username)
    email = models.EmailField(unique=True)

    # profile fields
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]  # username still required for AbstractUser
