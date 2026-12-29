"""Profile model."""

from django.db import models

from cride.users.models.users import User
from cride.utils.models import CRideModel


class Profile(CRideModel):
    """Public data and stats of a user."""

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    picture = models.ImageField(
        "profile picture",
        upload_to="users/pictures",
        blank=True,
        null=True,
    )
    biography = models.TextField(max_length=500, blank=True)

    rides_taken = models.PositiveIntegerField(default=0)
    rides_offered = models.PositiveIntegerField(default=0)
    reputation = models.FloatField(
        default=5.0,
        help_text="users reputation based on the rides taken and offered",
    )

    def __str__(self):
        return str(self.user)
