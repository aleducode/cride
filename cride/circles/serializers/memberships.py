"""Membership serializers."""

from rest_framework import serializers

from cride.circles.models import Membership
from cride.users.serializers import UserSerializer


class MembershipSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    invited_by = serializers.StringRelatedField()
    joined_at = serializers.DateTimeField(source="created", read_only=True)

    class Meta:
        model = Membership
        fields = [
            "user",
            "is_admin",
            "is_active",
            "used_invitations",
            "remaining_invitations",
            "invited_by",
            "rides_taken",
            "rides_offered",
            "joined_at",
        ]
        read_only_fields = fields


class JoinCircleSerializer(serializers.Serializer):
    invitation_code = serializers.CharField(min_length=8)


class MemberInvitationsSerializer(serializers.Serializer):
    used_invitations = MembershipSerializer(many=True)
    invitations = serializers.ListField(child=serializers.CharField())
