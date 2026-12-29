"""Rides admin."""

from django.contrib import admin

from cride.rides.models import Rating
from cride.rides.models import Ride


@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = [
        "__str__",
        "offered_by",
        "offered_in",
        "available_seats",
        "is_active",
    ]
    list_select_related = ["offered_by", "offered_in"]
    list_filter = ["is_active"]
    search_fields = ["departure_location", "arrival_location", "offered_by__username"]
    autocomplete_fields = ["offered_by", "offered_in", "passengers"]


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ["ride", "rating_user", "rated_user", "rating"]
    list_select_related = ["ride", "rating_user", "rated_user"]
    autocomplete_fields = ["ride", "circle", "rating_user", "rated_user"]
