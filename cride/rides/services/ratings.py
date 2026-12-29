"""Rating write operations."""

from django.db import transaction
from django.db.models import Avg
from django.utils import timezone
from django.utils.translation import gettext as _

from cride.rides.models import Rating
from cride.rides.models import Ride
from cride.rides.services.rides import lock_ride
from cride.users.models import Profile
from cride.users.models import User
from cride.utils.exceptions import ApplicationError


@transaction.atomic
def ride_rate(*, ride: Ride, passenger: User, rating: int, comments: str = "") -> Ride:
    """Rate a ride once per passenger and refresh the ride and driver averages."""
    ride = lock_ride(ride)
    if not ride.passengers.filter(pk=passenger.pk).exists():
        raise ApplicationError(
            _("Solo los pasajeros pueden calificar el viaje."),
            code="not_a_passenger",
        )
    if ride.departure_date >= timezone.now():
        raise ApplicationError(
            _("El viaje todavía no ha salido."),
            code="ride_not_started",
        )
    if Rating.objects.filter(ride=ride, rating_user=passenger).exists():
        raise ApplicationError(_("Ya calificaste este viaje."), code="already_rated")

    Rating.objects.create(
        ride=ride,
        circle=ride.offered_in,
        rating_user=passenger,
        rated_user=ride.offered_by,
        rating=rating,
        comments=comments,
    )
    ride.rating = _average_rating(ride=ride)
    ride.save(update_fields=["rating", "modified"])
    if ride.offered_by is not None:
        Profile.objects.filter(user=ride.offered_by).update(
            reputation=_average_rating(rated_user=ride.offered_by),
        )
    return ride


def _average_rating(**filters) -> float:
    return round(
        Rating.objects.filter(**filters).aggregate(value=Avg("rating"))["value"],
        1,
    )
