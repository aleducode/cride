"""Rides: seats, permissions, ratings and lifecycle."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from cride.circles.tests.factories import MembershipFactory
from cride.rides import services
from cride.rides.models import Ride
from cride.rides.tests.factories import RideFactory
from cride.users.tests.factories import UserFactory
from cride.utils.exceptions import ApplicationError

pytestmark = pytest.mark.django_db


def rides_url(circle, suffix=""):
    return f"/api/circles/{circle.slug_name}/rides/{suffix}"


def action_url(ride, action=""):
    return rides_url(ride.offered_in, f"{ride.pk}/{action}")


def member_of(ride):
    return MembershipFactory(circle=ride.offered_in).user


def ride_payload(**overrides):
    departure = timezone.now() + timedelta(hours=2)
    return {
        "available_seats": 2,
        "departure_location": "CU",
        "departure_date": departure.isoformat(),
        "arrival_location": "Santa Fe",
        "arrival_date": (departure + timedelta(hours=1)).isoformat(),
        **overrides,
    }


def test_offering_a_ride_updates_stats(api):
    member = MembershipFactory()
    response = api(member.user).post(rides_url(member.circle), ride_payload())
    assert response.status_code == 201, response.data
    assert response.data["offered_by"]["username"] == member.user.username
    for instance in (member, member.circle, member.user.profile):
        instance.refresh_from_db()
        assert instance.rides_offered == 1


def test_ride_must_arrive_after_departing(api):
    member = MembershipFactory()
    payload = ride_payload(arrival_date=timezone.now().isoformat())
    response = api(member.user).post(rides_url(member.circle), payload)
    assert response.status_code == 400
    assert "arrival_date" in response.data


def test_joining_takes_one_seat_once(api):
    ride = RideFactory(available_seats=2)
    client = api(member_of(ride))
    response = client.post(action_url(ride, "join/"))
    assert response.status_code == 200, response.data
    assert response.data["available_seats"] == 1
    assert client.post(action_url(ride, "join/")).data["code"] == "already_passenger"
    ride.refresh_from_db()
    assert ride.available_seats == 1


def test_who_cannot_join(api):
    ride = RideFactory()
    assert api(ride.offered_by).post(action_url(ride, "join/")).status_code == 403
    assert api(UserFactory()).post(action_url(ride, "join/")).status_code == 403


@pytest.mark.django_db(transaction=True)
def test_simultaneous_joins_never_oversell():
    ride = RideFactory(available_seats=2)
    passengers = [member_of(ride) for _ in range(6)]

    def join(passenger):
        try:
            services.ride_join(ride=ride, passenger=passenger)
        except ApplicationError as error:
            return error.code
        else:
            return "joined"
        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(join, passengers))
    assert sorted(results) == ["joined"] * 2 + ["ride_full"] * 4
    ride.refresh_from_db()
    assert (ride.available_seats, ride.passengers.count()) == (0, 2)


def test_only_the_driver_updates_and_finishes(api):
    ride = RideFactory(departed=True)
    intruder = api(member_of(ride))
    assert intruder.patch(action_url(ride), {"comments": "x"}).status_code == 403
    assert intruder.post(action_url(ride, "finish/")).status_code == 403
    response = api(ride.offered_by).post(action_url(ride, "finish/"))
    assert response.status_code == 200
    assert response.data["is_active"] is False


def test_departed_ride_cannot_be_modified(api):
    ride = RideFactory(departed=True)
    response = api(ride.offered_by).patch(action_url(ride), {"comments": "x"})
    assert (response.status_code, response.data["code"]) == (400, "ride_departed")


def test_passenger_rates_a_past_ride_once(api):
    ride = RideFactory(departed=True, is_active=False)
    passenger = member_of(ride)
    ride.passengers.add(passenger)
    url, payload = action_url(ride, "rate/"), {"rating": 3, "comment": "Bien"}

    assert api(member_of(ride)).post(url, payload).data["code"] == "not_a_passenger"
    response = api(passenger).post(url, payload)
    assert response.status_code == 200, response.data
    assert response.data["rating"] == 3.0
    ride.offered_by.profile.refresh_from_db()
    assert ride.offered_by.profile.reputation == 3.0
    assert api(passenger).post(url, payload).data["code"] == "already_rated"


def test_list_only_shows_bookable_rides_of_the_circle(api):
    ride = RideFactory()
    RideFactory(driver__circle=ride.offered_in, available_seats=0)
    RideFactory(driver__circle=ride.offered_in, departed=True)
    RideFactory()
    response = api(ride.offered_by).get(rides_url(ride.offered_in))
    assert [row["id"] for row in response.data["results"]] == [ride.pk]


def test_ride_of_another_circle_is_not_reachable(api):
    ride, other = RideFactory(), MembershipFactory()
    assert (
        api(other.user).get(rides_url(other.circle, f"{ride.pk}/")).status_code == 404
    )


def test_arrived_rides_are_finished():
    upcoming = RideFactory()
    arrived = RideFactory(departure_date=timezone.now() - timedelta(hours=3))
    assert services.rides_finish_arrived() == 1
    active = Ride.objects.filter(is_active=True)
    assert list(active) == [upcoming]
    assert arrived not in active


def test_ride_list_queries_are_constant(api):
    member = MembershipFactory()

    def add_rides(amount):
        for ride in RideFactory.create_batch(amount, driver__circle=member.circle):
            ride.passengers.add(UserFactory(), UserFactory())

    def count_queries():
        with CaptureQueriesContext(connection) as queries:
            assert api(member.user).get(rides_url(member.circle)).status_code == 200
        return len(queries)

    add_rides(1)
    one = count_queries()
    add_rides(15)
    assert count_queries() == one
    assert one <= 10
