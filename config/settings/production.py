"""Production settings. What changes per deploy comes from the environment."""

import sentry_sdk

from .base import *
from .base import DATABASES
from .base import MIDDLEWARE
from .base import env

SECRET_KEY = env("DJANGO_SECRET_KEY")
ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["comparteride.com"])
ADMIN_URL = env("DJANGO_ADMIN_URL")
DATABASES["default"]["CONN_MAX_AGE"] = 60

# Security
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = 60
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Static files are served by WhiteNoise, media files by S3
INSTALLED_APPS += ["storages", "anymail"]
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
AWS_STORAGE_BUCKET_NAME = env("DJANGO_AWS_STORAGE_BUCKET_NAME")
MEDIA_CACHE_SECONDS = 60 * 60 * 24 * 7
STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": AWS_STORAGE_BUCKET_NAME,
            "querystring_auth": False,
            "object_parameters": {"CacheControl": f"max-age={MEDIA_CACHE_SECONDS}"},
        },
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}

# Email
MAILERS = {"default": {"BACKEND": "anymail.backends.mailgun.EmailBackend"}}
ANYMAIL = {
    "MAILGUN_API_KEY": env("MAILGUN_API_KEY"),
    "MAILGUN_SENDER_DOMAIN": env("MAILGUN_DOMAIN"),
}

# Errors
sentry_sdk.init(
    dsn=env("SENTRY_DSN"),
    # Request bodies and user data can hold passwords and personal information.
    data_collection={"user_info": False, "http_bodies": []},
)
