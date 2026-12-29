"""Rating serializers."""

from rest_framework import serializers

from cride.rides.models import Rating


class RateRideSerializer(serializers.ModelSerializer):
    rating = serializers.IntegerField(min_value=1, max_value=5)
    comment = serializers.CharField(source="comments", required=False, allow_blank=True)

    class Meta:
        model = Rating
        fields = ["rating", "comment"]
