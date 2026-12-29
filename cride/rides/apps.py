from django.apps import AppConfig


class RidesAppConfig(AppConfig):
    name = "cride.rides"
    verbose_name = "Rides"
    # These tables predate BigAutoField; new apps should not set this.
    default_auto_field = "django.db.models.AutoField"
