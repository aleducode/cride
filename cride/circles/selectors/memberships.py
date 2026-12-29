"""Membership read operations."""

from typing import TYPE_CHECKING

from cride.circles.models import Circle
from cride.circles.models import Membership

if TYPE_CHECKING:
    from django.db.models import QuerySet


def memberships_active(*, circle: Circle) -> QuerySet[Membership]:
    """Active members of a circle, ready to be serialized without extra queries."""
    return Membership.objects.filter(circle=circle, is_active=True).select_related(
        "user__profile",
        "invited_by",
    )
