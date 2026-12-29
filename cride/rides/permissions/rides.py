"""Ride permissions."""

from rest_framework.permissions import SAFE_METHODS
from rest_framework.permissions import BasePermission


class IsRideOwner(BasePermission):
    """Allow access only to the driver."""

    def has_object_permission(self, request, view, obj):
        return obj.offered_by_id == request.user.pk


class IsRideOwnerOrReadOnly(IsRideOwner):
    """Any member can read a ride, only its driver can change it."""

    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or super().has_object_permission(
            request,
            view,
            obj,
        )


class IsNotRideOwner(BasePermission):
    """Drivers cannot be passengers of their own ride."""

    def has_object_permission(self, request, view, obj):
        return obj.offered_by_id != request.user.pk
