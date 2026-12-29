"""Profile serializers."""

from rest_framework import serializers

from cride.users.models import Profile


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["picture", "biography", "rides_taken", "rides_offered", "reputation"]
        read_only_fields = ["rides_taken", "rides_offered", "reputation"]
