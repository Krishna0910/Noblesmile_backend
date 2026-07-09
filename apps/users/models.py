from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from .managers import UserManager


class User(AbstractUser):
    class Gender(models.TextChoices):
        MALE = "MALE", _("Male")
        FEMALE = "FEMALE", _("Female")
        NOT_STATED = "NOT_STATED", _("Not stated")

    class Role(models.TextChoices):
        ADMIN = "ADMIN", _("Admin")
        PATIENT = "PATIENT", _("Patient")
        DOCTOR = "DOCTOR", _("Doctor")

    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    gender = models.CharField(
        max_length=20,
        choices=Gender.choices,
        default=Gender.NOT_STATED,
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PATIENT)

    account_non_expired = models.BooleanField(default=True)
    credentials_non_expired = models.BooleanField(default=True)
    account_non_locked = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    class Meta:
        ordering = ("id",)
        indexes = [
            models.Index(fields=("email",), name="users_email_idx"),
            models.Index(fields=("role",), name="users_role_idx"),
        ]

    def __str__(self) -> str:
        return self.email
