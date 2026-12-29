from django.apps import AppConfig


class CirclesAppConfig(AppConfig):
    name = "cride.circles"
    verbose_name = "Circles"
    # These tables predate BigAutoField; new apps should not set this.
    default_auto_field = "django.db.models.AutoField"
