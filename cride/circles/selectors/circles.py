"""Circle read operations."""

from typing import TYPE_CHECKING

from django.db.models import Count
from django.db.models import Q
from django.db.models import QuerySet

from cride.circles.models import Circle

if TYPE_CHECKING:
    from cride.users.models import User


def circles_public() -> QuerySet[Circle]:
    """Circles anyone can discover, with their number of active members."""
    return Circle.objects.filter(is_public=True).annotate(
        members_count=Count("membership", filter=Q(membership__is_active=True)),
    )


def circles_for_user(*, user: User) -> QuerySet[Circle]:
    """Circles where the user is an active member."""
    return Circle.objects.filter(membership__user=user, membership__is_active=True)
