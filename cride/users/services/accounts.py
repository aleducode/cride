"""Account write operations: sign up, verification and access."""

from django.contrib.auth.password_validation import validate_password
from django.core import signing
from django.db import transaction
from django.utils.translation import gettext as _
from rest_framework.authtoken.models import Token

from cride.users import tokens
from cride.users.models import Profile
from cride.users.models import User
from cride.users.tasks import send_confirmation_email
from cride.utils.exceptions import ApplicationError


@transaction.atomic
def user_signup(*, email: str, username: str, password: str, **attrs) -> User:
    """Create an unverified user with its profile and email a verification token."""
    validate_password(password, user=User(email=email, username=username, **attrs))
    user = User.objects.create_user(
        email=email,
        username=username,
        password=password,
        **attrs,
    )
    Profile.objects.create(user=user)
    transaction.on_commit(lambda: send_confirmation_email.delay(user.pk))
    return user


def user_verify_email(*, token: str) -> User:
    """Mark the user in the token as verified. Verifying twice is harmless."""
    try:
        payload = tokens.read_verification_token(token)
        user = User.objects.get(pk=payload["user_id"], email=payload["email"])
    except signing.SignatureExpired as exc:
        raise ApplicationError(
            _("El código de verificación venció."),
            code="token_expired",
        ) from exc
    except (signing.BadSignature, User.DoesNotExist) as exc:
        raise ApplicationError(
            _("El código de verificación no es válido."),
            code="token_invalid",
        ) from exc
    user.is_verified = True
    user.save(update_fields=["is_verified", "modified"])
    return user


def user_access_token(*, user: User) -> str:
    """Return the user's API token, creating it on the first login."""
    if not user.is_verified:
        raise ApplicationError(
            _("Verifica tu correo antes de iniciar sesión."),
            code="user_not_verified",
        )
    token, _created = Token.objects.get_or_create(user=user)
    return token.key
