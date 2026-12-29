"""Membership write operations."""

from typing import TYPE_CHECKING

from django.db import transaction
from django.db.models import F
from django.db.models.functions import Greatest
from django.utils import timezone
from django.utils.translation import gettext as _

from cride.circles.models import Circle
from cride.circles.models import Invitation
from cride.circles.models import Membership
from cride.utils.exceptions import ApplicationError

if TYPE_CHECKING:
    from cride.users.models import User


@transaction.atomic
def circle_join(*, circle: Circle, user: User, invitation_code: str) -> Membership:
    """Redeem an invitation. The new member never becomes an admin."""
    # The lock serializes joins: neither the limit nor the code can be overrun.
    circle = Circle.objects.select_for_update().get(pk=circle.pk)
    if Membership.objects.filter(circle=circle, user=user).exists():
        raise ApplicationError(
            _("El usuario ya pertenece o perteneció a este círculo."),
            code="already_member",
        )
    invitation = Invitation.objects.filter(
        circle=circle,
        code=invitation_code,
        used=False,
    ).first()
    if invitation is None:
        raise ApplicationError(
            _("El código de invitación no es válido."),
            code="invitation_invalid",
        )
    active_members = Membership.objects.filter(circle=circle, is_active=True).count()
    if circle.is_limited and active_members >= circle.members_limit:
        raise ApplicationError(
            _("El círculo llegó a su límite de miembros."),
            code="circle_full",
        )

    membership = Membership.objects.create(
        user=user,
        circle=circle,
        invited_by=invitation.issued_by,
    )
    invitation.used = True
    invitation.used_by = user
    invitation.used_at = timezone.now()
    invitation.save(update_fields=["used", "used_by", "used_at", "modified"])
    Membership.objects.filter(circle=circle, user=invitation.issued_by).update(
        used_invitations=F("used_invitations") + 1,
        remaining_invitations=Greatest(F("remaining_invitations") - 1, 0),
    )
    return membership


def membership_deactivate(*, membership: Membership) -> None:
    """Remove a member from the circle and keep its history."""
    membership.is_active = False
    membership.save(update_fields=["is_active", "modified"])
