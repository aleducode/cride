"""Ride read operations."""

from datetime import timedelta
from typing import TYPE_CHECKING

from django.utils import timezone

from cride.rides.models import Ride

if TYPE_CHECKING:
    from django.db.models import QuerySet

    from cride.circles.models import Circle

BOOKING_WINDOW = timedelta(minutes=10)


def rides_in_circle(*, circle: Circle) -> QuerySet[Ride]:
    """Every ride of a circle, ready to be serialized without extra queries."""
    return (
        Ride.objects.filter(offered_in=circle)
        .select_related("offered_by__profile", "offered_in")
        .prefetch_related("passengers__profile")
    )


def rides_bookable(*, circle: Circle) -> QuerySet[Ride]:
    """Rides someone can still join."""
    return rides_in_circle(circle=circle).filter(
        is_active=True,
        available_seats__gte=1,
        departure_date__gte=timezone.now() + BOOKING_WINDOW,
    )
