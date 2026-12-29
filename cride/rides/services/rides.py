"""Ride write operations.

Anything that depends on the current state of a ride locks its row first, so
simultaneous requests cannot oversell seats or overwrite each other.
"""

from django.db import transaction
from django.db.models import F
from django.utils import timezone
from django.utils.translation import gettext as _

from cride.circles.models import Circle
from cride.circles.models import Membership
from cride.rides.models import Ride
from cride.users.models import Profile
from cride.users.models import User
from cride.utils.exceptions import ApplicationError


def _increase_ride_stats(*, circle: Circle, user: User, field: str) -> None:
    """Add one to a counter in the circle, the membership and the profile."""
    increment = {field: F(field) + 1}
    Circle.objects.filter(pk=circle.pk).update(**increment)
    Membership.objects.filter(circle=circle, user=user).update(**increment)
    Profile.objects.filter(user=user).update(**increment)


def lock_ride(ride: Ride) -> Ride:
    return Ride.objects.select_for_update().get(pk=ride.pk)


@transaction.atomic
def ride_create(*, circle: Circle, driver: User, **attrs) -> Ride:
    """Offer a ride in a circle."""
    ride = Ride.objects.create(offered_in=circle, offered_by=driver, **attrs)
    _increase_ride_stats(circle=circle, user=driver, field="rides_offered")
    return ride


@transaction.atomic
def ride_update(*, ride: Ride, **attrs) -> Ride:
    """Change a ride that has not departed."""
    locked = lock_ride(ride)
    if locked.departure_date <= timezone.now():
        raise ApplicationError(
            _("No se puede modificar un viaje que ya salió."),
            code="ride_departed",
        )
    for field, value in attrs.items():
        setattr(locked, field, value)
    locked.save(update_fields=[*attrs, "modified"])
    return locked


@transaction.atomic
def ride_join(*, ride: Ride, passenger: User) -> Ride:
    """Take a seat in a ride."""
    ride = lock_ride(ride)
    if not ride.is_active or ride.departure_date <= timezone.now():
        raise ApplicationError(
            _("Ya no puedes unirte a este viaje."),
            code="ride_closed",
        )
    if ride.passengers.filter(pk=passenger.pk).exists():
        raise ApplicationError(_("Ya estás en este viaje."), code="already_passenger")
    if ride.available_seats == 0:
        raise ApplicationError(_("El viaje ya está lleno."), code="ride_full")

    ride.passengers.add(passenger)
    ride.available_seats -= 1
    ride.save(update_fields=["available_seats", "modified"])
    _increase_ride_stats(circle=ride.offered_in, user=passenger, field="rides_taken")
    return ride


@transaction.atomic
def ride_finish(*, ride: Ride) -> Ride:
    """Mark a ride as finished. Finishing twice is harmless."""
    ride = lock_ride(ride)
    if ride.departure_date >= timezone.now():
        raise ApplicationError(
            _("El viaje todavía no ha salido."),
            code="ride_not_started",
        )
    ride.is_active = False
    ride.save(update_fields=["is_active", "modified"])
    return ride


def rides_finish_arrived() -> int:
    """Deactivate every ride whose arrival time has passed and return how many."""
    return Ride.objects.filter(is_active=True, arrival_date__lte=timezone.now()).update(
        is_active=False,
    )
