from django.apps import AppConfig


class UsersAppConfig(AppConfig):
    name = "cride.users"
    verbose_name = "Users"
    # These tables predate BigAutoField; new apps should not set this.
    default_auto_field = "django.db.models.AutoField"
