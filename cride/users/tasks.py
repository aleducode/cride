"""Users async tasks."""

from celery import shared_task
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.translation import gettext as _

from cride.users.models import User
from cride.users.tokens import make_verification_token


@shared_task(autoretry_for=(OSError,), retry_backoff=True, max_retries=3)
def send_confirmation_email(user_id: int) -> None:
    """Email the token. SMTP and HTTP failures (both OSError) are retried."""
    user = User.objects.get(pk=user_id)
    if user.is_verified:
        return
    context = {"user": user, "token": make_verification_token(user)}
    send_mail(
        subject=_("¡Hola, @%(username)s! Verifica tu cuenta de Comparte Ride")
        % {"username": user.username},
        message=render_to_string("email/users/account_verification.txt", context),
        html_message=render_to_string("email/users/account_verification.html", context),
        from_email=None,
        recipient_list=[user.email],
    )
