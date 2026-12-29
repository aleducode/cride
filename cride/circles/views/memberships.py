"""Memberships endpoints."""

from drf_spectacular.utils import extend_schema
from rest_framework import mixins
from rest_framework import status
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from cride.circles import selectors
from cride.circles import services
from cride.circles.models import Membership
from cride.circles.permissions import IsActiveCircleMember
from cride.circles.permissions import IsSelfMember
from cride.circles.permissions import IsSelfOrCircleAdminOrReadOnly
from cride.circles.serializers import JoinCircleSerializer
from cride.circles.serializers import MemberInvitationsSerializer
from cride.circles.serializers import MembershipSerializer
from cride.circles.views.mixins import CircleScopedMixin
from cride.circles.views.mixins import circle_scoped_schema


@circle_scoped_schema
class MembershipViewSet(
    CircleScopedMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Members of a circle."""

    queryset = Membership.objects.none()  # Only tells the schema which model this is.
    serializer_class = MembershipSerializer
    permission_classes = [
        IsAuthenticated,
        IsActiveCircleMember,
        IsSelfOrCircleAdminOrReadOnly,
    ]
    lookup_field = "user__username"
    lookup_url_kwarg = "username"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return super().get_queryset()
        return selectors.memberships_active(circle=self.circle)

    def get_permissions(self):
        """Whoever redeems an invitation is not a member yet."""
        if self.action == "create":
            return [IsAuthenticated()]
        return super().get_permissions()

    @extend_schema(request=JoinCircleSerializer, responses={201: MembershipSerializer})
    def create(self, request, *args, **kwargs):
        serializer = JoinCircleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        membership = services.circle_join(
            circle=self.circle,
            user=request.user,
            **serializer.validated_data,
        )
        return Response(
            self.get_serializer(membership).data,
            status=status.HTTP_201_CREATED,
        )

    def perform_destroy(self, instance):
        services.membership_deactivate(membership=instance)

    @extend_schema(responses=MemberInvitationsSerializer)
    @action(
        detail=True,
        methods=["get"],
        permission_classes=[IsAuthenticated, IsActiveCircleMember, IsSelfMember],
    )
    def invitations(self, request, *args, **kwargs):
        """People this member invited and the codes it can still share."""
        membership = self.get_object()
        data = {
            "used_invitations": self.get_queryset().filter(invited_by=membership.user),
            "invitations": services.invitations_ensure(membership=membership),
        }
        serializer = MemberInvitationsSerializer(
            data,
            context=self.get_serializer_context(),
        )
        return Response(serializer.data)
