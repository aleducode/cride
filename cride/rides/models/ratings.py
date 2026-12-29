"""Rating model."""

from django.conf import settings
from django.db import models

from cride.rides.models.rides import Ride
from cride.utils.models import CRideModel


class Rating(CRideModel):
    """Score from 1 to 5 that a passenger gives to a ride and its driver."""

    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name="rated_ride")
    circle = models.ForeignKey("circles.Circle", on_delete=models.CASCADE)
    rating_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        help_text="User that emits the rating",
        related_name="rating_user",
    )
    rated_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        help_text="User that receives the rating.",
        related_name="rated_user",
    )
    comments = models.TextField(blank=True)
    rating = models.IntegerField(default=1)

    class Meta(CRideModel.Meta):
        constraints = [
            models.UniqueConstraint(
                fields=["ride", "rating_user"],
                name="rides_rating_unique",
            ),
            models.CheckConstraint(
                condition=models.Q(rating__gte=1, rating__lte=5),
                name="rides_rating_range",
            ),
        ]

    def __str__(self):
        return f"@{self.rating_user} rated {self.rating} @{self.rated_user}"
