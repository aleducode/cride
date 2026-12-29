"""Reusable pieces for endpoints nested under a circle."""

from django.shortcuts import get_object_or_404
from django.utils.functional import cached_property
from drf_spectacular.utils import OpenApiParameter
from drf_spectacular.utils import extend_schema

from cride.circles.models import Circle

# Documents the URL parameter that CircleScopedMixin consumes.
circle_scoped_schema = extend_schema(
    parameters=[OpenApiParameter("slug_name", str, OpenApiParameter.PATH)],
)


class CircleScopedMixin:
    """Resolve the circle of ``/circles/{slug_name}/...`` or return 404."""

    @cached_property
    def circle(self) -> Circle:
        return get_object_or_404(Circle, slug_name=self.kwargs["slug_name"])
