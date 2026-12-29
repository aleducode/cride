"""Profile write operations."""

from cride.users.models import Profile
from cride.users.models import User


def profile_update(*, user: User, **attrs) -> Profile:
    """Update the public profile of a user."""
    profile, _created = Profile.objects.update_or_create(user=user, defaults=attrs)
    return profile
