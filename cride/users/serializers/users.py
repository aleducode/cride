"""User serializers."""

from rest_framework import serializers

from cride.users.models import User
from cride.users.serializers.profiles import ProfileSerializer


class UserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "profile",
        ]
        # Changing the email would bypass its verification.
        read_only_fields = ["email"]
