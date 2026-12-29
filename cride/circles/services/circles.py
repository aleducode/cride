"""Circle write operations."""

from typing import TYPE_CHECKING

from django.db import transaction

from cride.circles.models import Circle
from cride.circles.models import Membership

if TYPE_CHECKING:
    from cride.users.models import User

FOUNDER_INVITATIONS = 10


@transaction.atomic
def circle_create(*, founder: User, **attrs) -> Circle:
    """Create a circle and make its founder the first admin."""
    circle = Circle.objects.create(**attrs)
    Membership.objects.create(
        user=founder,
        circle=circle,
        is_admin=True,
        remaining_invitations=FOUNDER_INVITATIONS,
    )
    return circle
