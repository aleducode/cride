"""Membership model."""

from django.conf import settings
from django.db import models

from cride.circles.models.circles import Circle
from cride.utils.models import CRideModel


class Membership(CRideModel):
    """Relationship between a user and a circle."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    circle = models.ForeignKey(Circle, on_delete=models.CASCADE)
    is_admin = models.BooleanField(
        default=False,
        help_text="circle admins can update the circles data and manage its members.",
    )
    used_invitations = models.PositiveSmallIntegerField(default=0)
    remaining_invitations = models.PositiveSmallIntegerField(default=0)
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="invited_by",
    )

    rides_offered = models.PositiveIntegerField(default=0)
    rides_taken = models.PositiveIntegerField(default=0)

    is_active = models.BooleanField(
        default=True,
        help_text="only active user are allow to interact in the circle.",
    )

    class Meta(CRideModel.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["circle", "user"],
                name="circles_membership_unique",
            ),
        ]

    def __str__(self):
        return f"@{self.user} at #{self.circle.slug_name}"
