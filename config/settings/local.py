"""Development settings."""

from .base import *
from .base import MIDDLEWARE
from .base import env

DEBUG = True
SECRET_KEY = env(
    "DJANGO_SECRET_KEY",
    default="insecure-local-development-key-not-for-production",
)
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "0.0.0.0", "django"]  # noqa: S104

# Mailpit catches every email: http://localhost:8025
MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
        "OPTIONS": {"host": env("EMAIL_HOST"), "port": env.int("EMAIL_PORT")},
    },
}

# Silk records the SQL of each request: http://localhost:8000/silk/ (staff only)
INSTALLED_APPS += ["silk", "django_extensions"]
MIDDLEWARE = ["silk.middleware.SilkyMiddleware", *MIDDLEWARE]
SILKY_AUTHENTICATION = True
SILKY_AUTHORISATION = True
SILKY_MAX_RECORDED_REQUESTS = 10_000
# Request bodies hold passwords and tokens, so Silk keeps none of them.
SILKY_MAX_REQUEST_BODY_SIZE = 0
SILKY_MAX_RESPONSE_BODY_SIZE = 0
