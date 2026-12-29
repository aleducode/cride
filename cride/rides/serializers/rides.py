"""Ride serializers."""

from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from cride.rides.models import Ride
from cride.rides.selectors import BOOKING_WINDOW
from cride.users.serializers import UserSerializer

MAX_SEATS = 15


class RideSerializer(serializers.ModelSerializer):
    offered_by = UserSerializer(read_only=True)
    offered_in = serializers.StringRelatedField()
    passengers = UserSerializer(read_only=True, many=True)
    # Zero is valid here: the driver can stop taking passengers.
    available_seats = serializers.IntegerField(min_value=0, max_value=MAX_SEATS)

    class Meta:
        model = Ride
        fields = [
            "id",
            "offered_by",
            "offered_in",
            "passengers",
            "available_seats",
            "comments",
            "departure_location",
            "departure_date",
            "arrival_location",
            "arrival_date",
            "rating",
            "is_active",
            "created",
            "modified",
        ]
        read_only_fields = ["rating"]

    def validate_departure_date(self, value):
        unchanged = self.instance is not None and self.instance.departure_date == value
        if not unchanged and value < timezone.now() + BOOKING_WINDOW:
            raise serializers.ValidationError(
                _("El viaje debe salir en 10 minutos o más."),
            )
        return value

    def validate(self, attrs):
        departure = attrs.get(
            "departure_date",
            getattr(self.instance, "departure_date", None),
        )
        arrival = attrs.get(
            "arrival_date",
            getattr(self.instance, "arrival_date", None),
        )
        if arrival <= departure:
            raise serializers.ValidationError(
                {"arrival_date": _("La llegada debe ser después de la salida.")},
            )
        return attrs


class CreateRideSerializer(RideSerializer):
    available_seats = serializers.IntegerField(min_value=1, max_value=MAX_SEATS)

    class Meta(RideSerializer.Meta):
        read_only_fields = ["rating", "is_active"]
