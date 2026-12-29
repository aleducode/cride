from datetime import timedelta

import factory
from django.utils import timezone

from cride.circles.tests.factories import MembershipFactory
from cride.rides.models import Ride


class RideFactory(factory.django.DjangoModelFactory):
    """Ride leaving in an hour, offered by an active member of its circle."""

    class Meta:
        model = Ride

    class Params:
        driver = factory.SubFactory(MembershipFactory)
        departed = factory.Trait(
            departure_date=factory.LazyFunction(
                lambda: timezone.now() - timedelta(minutes=30),
            ),
        )

    offered_by = factory.SelfAttribute("driver.user")
    offered_in = factory.SelfAttribute("driver.circle")
    available_seats = 3
    departure_location = "Ciudad Universitaria"
    departure_date = factory.LazyFunction(lambda: timezone.now() + timedelta(hours=1))
    arrival_location = "Santa Fe"
    arrival_date = factory.LazyAttribute(
        lambda ride: ride.departure_date + timedelta(hours=1),
    )
