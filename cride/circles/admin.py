"""Circles admin."""

import csv
from datetime import timedelta

from django.contrib import admin
from django.db.models import Count
from django.http import HttpResponse
from django.utils import timezone

from cride.circles.models import Circle
from cride.circles.models import Invitation
from cride.circles.models import Membership
from cride.rides.models import Ride


@admin.register(Circle)
class CircleAdmin(admin.ModelAdmin):
    list_display = [
        "slug_name",
        "name",
        "is_public",
        "verified",
        "is_limited",
        "members_limit",
    ]
    list_filter = ["is_public", "verified", "is_limited"]
    search_fields = ["slug_name", "name"]
    actions = ["make_verified", "make_unverified", "download_todays_rides"]

    @admin.action(description="Marcar los círculos como verificados")
    def make_verified(self, request, queryset):
        queryset.update(verified=True)

    @admin.action(description="Quitar la verificación de los círculos")
    def make_unverified(self, request, queryset):
        queryset.update(verified=False)

    @admin.action(description="Descargar los viajes de hoy")
    def download_todays_rides(self, request, queryset):
        """Export the rides that depart today in the project's time zone."""
        start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
        rides = (
            Ride.objects.filter(
                offered_in__in=queryset,
                departure_date__gte=start,
                departure_date__lt=start + timedelta(days=1),
            )
            .annotate(passengers_count=Count("passengers"))
            .order_by("departure_date")
        )
        columns = [
            "id",
            "passengers_count",
            "departure_location",
            "departure_date",
            "arrival_location",
            "arrival_date",
            "rating",
        ]
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="rides.csv"'
        writer = csv.writer(response)
        writer.writerow(columns)
        writer.writerows(rides.values_list(*columns))
        return response


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ["user", "circle", "is_admin", "is_active", "remaining_invitations"]
    list_select_related = ["user", "circle"]
    list_filter = ["is_admin", "is_active"]
    search_fields = ["user__username", "circle__slug_name"]
    autocomplete_fields = ["user", "circle", "invited_by"]


@admin.register(Invitation)
class InvitationAdmin(admin.ModelAdmin):
    list_display = ["code", "circle", "issued_by", "used", "used_at"]
    list_select_related = ["circle", "issued_by"]
    list_filter = ["used"]
    search_fields = ["code", "circle__slug_name"]
    autocomplete_fields = ["circle", "issued_by", "used_by"]
