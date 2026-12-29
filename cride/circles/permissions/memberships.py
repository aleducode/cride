"""Membership permissions."""

from rest_framework.permissions import SAFE_METHODS
from rest_framework.permissions import BasePermission

from cride.circles.models import Membership
from cride.circles.permissions.circles import is_circle_admin


class IsActiveCircleMember(BasePermission):
    """Allow only active members of ``view.circle`` (see CircleScopedMixin)."""

    def has_permission(self, request, view):
        return Membership.objects.filter(
            user=request.user,
            circle=view.circle,
            is_active=True,
        ).exists()


class IsSelfOrCircleAdminOrReadOnly(BasePermission):
    """Members can leave a circle; only admins can remove other people."""

    def has_object_permission(self, request, view, obj):
        return (
            request.method in SAFE_METHODS
            or obj.user_id == request.user.pk
            or is_circle_admin(request.user, obj.circle_id)
        )


class IsSelfMember(BasePermission):
    """Allow access only to the member's own data."""

    def has_object_permission(self, request, view, obj):
        return obj.user_id == request.user.pk
