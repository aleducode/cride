"""Rides endpoints."""

from drf_spectacular.utils import extend_schema
from rest_framework import mixins
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.filters import OrderingFilter
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from cride.circles.permissions import IsActiveCircleMember
from cride.circles.views.mixins import CircleScopedMixin
from cride.circles.views.mixins import circle_scoped_schema
from cride.rides import selectors
from cride.rides import services
from cride.rides.models import Ride
from cride.rides.permissions import IsNotRideOwner
from cride.rides.permissions import IsRideOwner
from cride.rides.permissions import IsRideOwnerOrReadOnly
from cride.rides.serializers import CreateRideSerializer
from cride.rides.serializers import RateRideSerializer
from cride.rides.serializers import RideSerializer


@circle_scoped_schema
class RideViewSet(
    CircleScopedMixin,
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Rides of a circle. The list only shows the ones that can be joined."""

    queryset = Ride.objects.none()  # Only tells the schema which model this is.
    serializer_class = RideSerializer
    permission_classes = [IsAuthenticated, IsActiveCircleMember, IsRideOwnerOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = ["departure_location", "arrival_location"]
    ordering_fields = ["departure_date", "arrival_date", "available_seats"]
    ordering = ["departure_date", "arrival_date", "available_seats"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return super().get_queryset()
        if self.action == "list":
            return selectors.rides_bookable(circle=self.circle)
        return selectors.rides_in_circle(circle=self.circle)

    def get_serializer_class(self):
        if self.action == "create":
            return CreateRideSerializer
        return super().get_serializer_class()

    def perform_create(self, serializer):
        serializer.instance = services.ride_create(
            circle=self.circle,
            driver=self.request.user,
            **serializer.validated_data,
        )

    def perform_update(self, serializer):
        serializer.instance = services.ride_update(
            ride=serializer.instance,
            **serializer.validated_data,
        )

    @extend_schema(request=None, responses=RideSerializer)
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated, IsActiveCircleMember, IsNotRideOwner],
    )
    def join(self, request, *args, **kwargs):
        ride = services.ride_join(ride=self.get_object(), passenger=request.user)
        return Response(self.get_serializer(ride).data)

    @extend_schema(request=None, responses=RideSerializer)
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated, IsActiveCircleMember, IsRideOwner],
    )
    def finish(self, request, *args, **kwargs):
        ride = services.ride_finish(ride=self.get_object())
        return Response(self.get_serializer(ride).data)

    @extend_schema(request=RateRideSerializer, responses=RideSerializer)
    @action(
        detail=True,
        methods=["post"],
        permission_classes=[IsAuthenticated, IsActiveCircleMember],
    )
    def rate(self, request, *args, **kwargs):
        serializer = RateRideSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ride = services.ride_rate(
            ride=self.get_object(),
            passenger=request.user,
            **serializer.validated_data,
        )
        return Response(self.get_serializer(ride).data)
