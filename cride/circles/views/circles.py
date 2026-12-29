"""Circles endpoints."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated

from cride.circles import selectors
from cride.circles import services
from cride.circles.models import Circle
from cride.circles.permissions import IsCircleAdminOrReadOnly
from cride.circles.serializers import CircleSerializer


class CircleViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """Discover, create and manage circles."""

    queryset = Circle.objects.all()
    serializer_class = CircleSerializer
    permission_classes = [IsAuthenticated, IsCircleAdminOrReadOnly]
    lookup_field = "slug_name"
    filter_backends = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields = ["slug_name", "name"]
    filterset_fields = ["verified", "is_limited"]
    ordering_fields = [
        "rides_offered",
        "rides_taken",
        "name",
        "created",
        "members_limit",
    ]

    def get_queryset(self):
        if self.action == "list":
            return selectors.circles_public().order_by(
                "-members_count",
                "-rides_offered",
                "-rides_taken",
                "pk",
            )
        return super().get_queryset()

    def perform_create(self, serializer):
        serializer.instance = services.circle_create(
            founder=self.request.user,
            **serializer.validated_data,
        )
