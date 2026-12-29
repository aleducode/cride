"""Invitation write operations."""

from django.db import transaction

from cride.circles.models import Invitation
from cride.circles.models import Membership


@transaction.atomic
def invitations_ensure(*, membership: Membership) -> list[str]:
    """Return the member's unused codes, creating the missing ones."""
    # Lock the member so two simultaneous requests cannot exceed the quota.
    membership = Membership.objects.select_for_update().get(pk=membership.pk)
    codes = list(
        Invitation.objects.filter(
            circle_id=membership.circle_id,
            issued_by_id=membership.user_id,
            used=False,
        ).values_list("code", flat=True),
    )
    missing = max(membership.remaining_invitations - len(codes), 0)
    created = Invitation.objects.bulk_create(
        Invitation(circle_id=membership.circle_id, issued_by_id=membership.user_id)
        for _i in range(missing)
    )
    return codes + [invitation.code for invitation in created]
