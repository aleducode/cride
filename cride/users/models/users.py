"""User model."""

from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models

from cride.utils.models import CRideModel

phone_validator = RegexValidator(
    regex=r"^\+?1?\d{9,15}$",
    message="El teléfono debe tener el formato +99999999999.",
)


class User(CRideModel, AbstractUser):
    """Custom user that logs in with its email."""

    email = models.EmailField(
        "email address",
        unique=True,
        error_messages={"unique": "Ya existe un usuario con ese correo."},
    )
    phone_number = models.CharField(
        validators=[phone_validator],
        max_length=17,
        blank=True,
    )
    is_client = models.BooleanField("client", default=True)
    is_verified = models.BooleanField(
        "verified",
        default=False,
        help_text="set to true when address email have verified",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "first_name", "last_name"]

    def __str__(self):
        return self.username
