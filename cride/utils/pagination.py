"""API pagination."""

from rest_framework.pagination import LimitOffsetPagination


class DefaultPagination(LimitOffsetPagination):
    """Limit/offset pagination that never returns a whole table."""

    default_limit = 50
    max_limit = 100
