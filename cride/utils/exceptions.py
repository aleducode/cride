"""Domain errors and their translation to HTTP."""

from django.utils.translation import gettext_lazy as _
from rest_framework import exceptions
from rest_framework import status
from rest_framework import views


class ApplicationError(Exception):
    """A business rule was broken.

    Services raise it and know nothing about HTTP. ``exception_handler`` turns it
    into a 400 with a readable ``detail`` and a stable ``code`` for clients.
    """

    def __init__(self, message, *, code: str) -> None:
        super().__init__(message)
        self.message = message
        self.code = code


class BusinessRuleViolation(exceptions.APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = _("La operación no está permitida.")
    default_code = "business_rule"


def exception_handler(exc, context):
    """Extend DRF's handler, which also rolls back the ATOMIC_REQUESTS transaction."""
    if isinstance(exc, ApplicationError):
        violation = BusinessRuleViolation(exc.message)
        response = views.exception_handler(violation, context)
        response.data["code"] = exc.code
        return response
    return views.exception_handler(exc, context)
