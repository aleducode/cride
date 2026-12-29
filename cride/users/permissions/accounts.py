"""Account permissions."""

from rest_framework.permissions import BasePermission


class IsAccountOwner(BasePermission):
    """Allow access only to the requesting user's own account."""

    def has_object_permission(self, request, view, obj):
        return request.user == obj
