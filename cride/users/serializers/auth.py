"""Sign up, login and verification serializers."""

from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from cride.users.models import User
from cride.users.serializers.users import UserSerializer


class SignUpSerializer(serializers.ModelSerializer):
    username = serializers.SlugField(
        min_length=4,
        max_length=14,
        validators=[UniqueValidator(queryset=User.objects.all())],
    )
    password = serializers.CharField(write_only=True, max_length=128)
    password_confirmation = serializers.CharField(write_only=True, max_length=128)

    class Meta:
        model = User
        fields = [
            "email",
            "username",
            "phone_number",
            "first_name",
            "last_name",
            "password",
            "password_confirmation",
        ]
        extra_kwargs = {
            field: {"required": True, "allow_blank": False}
            for field in ("phone_number", "first_name", "last_name")
        }

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("password_confirmation"):
            raise serializers.ValidationError(
                {"password_confirmation": _("Las contraseñas no coinciden.")},
            )
        return attrs


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            self.context["request"],
            username=attrs["email"],
            password=attrs["password"],
        )
        if user is None:
            raise serializers.ValidationError(_("Correo o contraseña incorrectos."))
        return {"user": user}


class LoginResponseSerializer(serializers.Serializer):
    user = UserSerializer()
    access_token = serializers.CharField()


class VerifyAccountSerializer(serializers.Serializer):
    token = serializers.CharField(write_only=True)


class MessageSerializer(serializers.Serializer):
    message = serializers.CharField()
