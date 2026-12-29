"""Ride model."""

from django.conf import settings
from django.db import models
from django.utils import timezone

from cride.utils.models import CRideModel


class Ride(CRideModel):
    """Trip offered by a member inside a circle."""

    offered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
    )
    offered_in = models.ForeignKey(
        "circles.Circle",
        on_delete=models.SET_NULL,
        null=True,
    )
    passengers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="passengers",
        blank=True,
    )

    # Seats still free: joining a ride takes one.
    available_seats = models.PositiveSmallIntegerField(default=1)
    comments = models.TextField(blank=True)

    departure_location = models.CharField(max_length=255)
    departure_date = models.DateTimeField()
    arrival_location = models.CharField(max_length=255)
    arrival_date = models.DateTimeField()

    rating = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(
        "active status",
        default=True,
        help_text="Used for disabling the ride or marking it as finished.",
    )

    class Meta(CRideModel.Meta):
        indexes = [
            models.Index(
                fields=["offered_in", "departure_date"],
                name="rides_ride_circle_date_idx",
            ),
            models.Index(
                fields=["arrival_date"],
                condition=models.Q(is_active=True),
                name="rides_ride_active_arrival_idx",
            ),
        ]

    def __str__(self):
        departure = timezone.localtime(self.departure_date)
        route = f"{self.departure_location} to {self.arrival_location}"
        return f"{route} | {departure:%Y-%m-%d %H:%M}"
