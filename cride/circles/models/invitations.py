"""Invitation model."""

import secrets
from string import ascii_uppercase
from string import digits

from django.conf import settings
from django.db import models

from cride.circles.models.circles import Circle
from cride.utils.models import CRideModel

INVITATION_CODE_ALPHABET = ascii_uppercase + digits + ".-"


INVITATION_CODE_LENGTH = 10


def generate_invitation_code() -> str:
    """Return a random code. Collisions are rejected by the unique constraint."""
    return "".join(
        secrets.choice(INVITATION_CODE_ALPHABET) for _ in range(INVITATION_CODE_LENGTH)
    )


class Invitation(CRideModel):
    """Single-use code that grants access to a circle."""

    code = models.CharField(
        max_length=50,
        unique=True,
        default=generate_invitation_code,
    )
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        help_text="Cride member that is providing the invitation.",
        related_name="issued_by",
    )
    used_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        help_text="User tht used the code to enter the circle.",
    )
    circle = models.ForeignKey(Circle, on_delete=models.CASCADE)
    used = models.BooleanField(default=False)
    used_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"#{self.circle.slug_name}: {self.code}"
