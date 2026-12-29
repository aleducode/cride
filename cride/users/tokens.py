"""Signed tokens that prove ownership of an email."""

from typing import TYPE_CHECKING

from django.core import signing

if TYPE_CHECKING:
    from cride.users.models import User

VERIFICATION_SALT = "users.email-verification"
VERIFICATION_MAX_AGE_SECONDS = 3 * 24 * 60 * 60


def make_verification_token(user: User) -> str:
    payload = {"user_id": user.pk, "email": user.email}
    return signing.dumps(payload, salt=VERIFICATION_SALT)


def read_verification_token(token: str) -> dict:
    """Return the token payload, or raise ``signing.BadSignature``."""
    return signing.loads(
        token,
        salt=VERIFICATION_SALT,
        max_age=VERIFICATION_MAX_AGE_SECONDS,
    )
