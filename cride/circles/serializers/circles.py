"""Circle serializers."""

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from cride.circles.models import Circle
from cride.users.serializers import UserSerializer


class CircleSerializer(serializers.ModelSerializer):
    members_limit = serializers.IntegerField(
        required=False,
        min_value=10,
        max_value=32000,
    )

    class Meta:
        model = Circle
        fields = [
            "id",
            "name",
            "slug_name",
            "about",
            "picture",
            "rides_offered",
            "rides_taken",
            "verified",
            "is_public",
            "is_limited",
            "members_limit",
        ]
        read_only_fields = ["is_public", "verified", "rides_offered", "rides_taken"]

    def validate(self, attrs):
        """A limit only makes sense in limited circles, and those always need one."""
        is_limited = attrs.get(
            "is_limited",
            getattr(self.instance, "is_limited", False),
        )
        if not is_limited:
            if attrs.get("members_limit"):
                raise serializers.ValidationError(
                    {
                        "members_limit": _(
                            "Solo los círculos limitados tienen límite de miembros.",
                        ),
                    },
                )
            return {**attrs, "members_limit": 0}
        if not attrs.get("members_limit", getattr(self.instance, "members_limit", 0)):
            raise serializers.ValidationError(
                {
                    "members_limit": _(
                        "Un círculo limitado necesita un límite de miembros.",
                    ),
                },
            )
        return attrs


class UserWithCirclesSerializer(serializers.Serializer):
    """Lives here, not in users, so the dependency goes one way: circles -> users."""

    user = UserSerializer()
    circles = CircleSerializer(many=True)
