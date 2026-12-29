"""Users admin."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from cride.users.models import Profile
from cride.users.models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = [
        "email",
        "username",
        "first_name",
        "last_name",
        "is_staff",
        "is_client",
    ]
    list_filter = ["is_staff", "is_client", "is_verified", "created"]
    fieldsets = (
        *UserAdmin.fieldsets,
        ("Comparte Ride", {"fields": ["phone_number", "is_client", "is_verified"]}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ["wide"],
                "fields": [
                    "email",
                    "username",
                    "usable_password",
                    "password1",
                    "password2",
                ],
            },
        ),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ["user", "reputation", "rides_taken", "rides_offered"]
    list_select_related = ["user"]
    list_filter = ["reputation"]
    search_fields = [
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
    ]
    autocomplete_fields = ["user"]
