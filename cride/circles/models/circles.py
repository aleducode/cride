"""Circle model."""

from django.conf import settings
from django.db import models

from cride.utils.models import CRideModel


class Circle(CRideModel):
    """Private group where rides are offered and taken by its members."""

    name = models.CharField("circle name", max_length=140)
    slug_name = models.SlugField(unique=True, max_length=40)
    about = models.CharField("circle description", max_length=255)
    picture = models.ImageField(upload_to="circles/picture", blank=True, null=True)
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        through="circles.Membership",
        through_fields=("circle", "user"),
    )

    rides_offered = models.PositiveIntegerField(default=0)
    rides_taken = models.PositiveIntegerField(default=0)

    verified = models.BooleanField(
        "verified circle",
        default=False,
        help_text="verified circles are also known as official communities.",
    )
    is_public = models.BooleanField(
        default=True,
        help_text="Public circles are listed so everyone knows they exist.",
    )
    is_limited = models.BooleanField(
        "limited",
        default=False,
        help_text="limited circles can grow up to a fixed number of members",
    )
    members_limit = models.PositiveIntegerField(
        default=0,
        help_text="Maximum number of members of a limited circle.",
    )

    class Meta(CRideModel.Meta):
        ordering = ["-rides_taken", "-rides_offered"]

    def __str__(self):
        return self.name
