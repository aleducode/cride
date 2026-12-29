"""Circle permissions."""

from rest_framework.permissions import SAFE_METHODS
from rest_framework.permissions import BasePermission

from cride.circles.models import Membership


def is_circle_admin(user, circle) -> bool:
    return Membership.objects.filter(
        user=user,
        circle=circle,
        is_admin=True,
        is_active=True,
    ).exists()


class IsCircleAdminOrReadOnly(BasePermission):
    """Anyone can read a circle, only its admins can change it."""

    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or is_circle_admin(request.user, obj)
