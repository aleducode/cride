"""Users endpoints."""

from django.utils.translation import gettext as _
from drf_spectacular.utils import extend_schema
from rest_framework import mixins
from rest_framework import status
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from cride.circles import selectors as circle_selectors
from cride.circles.serializers import UserWithCirclesSerializer
from cride.users import services
from cride.users.models import User
from cride.users.permissions import IsAccountOwner
from cride.users.serializers import LoginResponseSerializer
from cride.users.serializers import LoginSerializer
from cride.users.serializers import MessageSerializer
from cride.users.serializers import ProfileSerializer
from cride.users.serializers import SignUpSerializer
from cride.users.serializers import UserSerializer
from cride.users.serializers import VerifyAccountSerializer

# For people without a token yet. The "auth" throttle limits brute force.
PUBLIC_ACTION = {
    "detail": False,
    "methods": ["post"],
    "permission_classes": [AllowAny],
    "authentication_classes": [],
    "throttle_scope": "auth",
}


class UserViewSet(
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    viewsets.GenericViewSet,
):
    """Sign up, login, verification and the requesting user's own account."""

    queryset = User.objects.filter(is_active=True, is_client=True).select_related(
        "profile",
    )
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAccountOwner]
    throttle_scope = None
    lookup_field = "username"

    @extend_schema(responses=UserWithCirclesSerializer)
    def retrieve(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = UserWithCirclesSerializer(
            {"user": user, "circles": circle_selectors.circles_for_user(user=user)},
            context=self.get_serializer_context(),
        )
        return Response(serializer.data)

    @extend_schema(responses={201: UserSerializer})
    @action(**PUBLIC_ACTION, serializer_class=SignUpSerializer)
    def signup(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = services.user_signup(**serializer.validated_data)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    @extend_schema(responses={201: LoginResponseSerializer})
    @action(**PUBLIC_ACTION, serializer_class=LoginSerializer)
    def login(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        data = {"user": user, "access_token": services.user_access_token(user=user)}
        response = LoginResponseSerializer(data, context=self.get_serializer_context())
        return Response(response.data, status=status.HTTP_201_CREATED)

    @extend_schema(responses=MessageSerializer)
    @action(**PUBLIC_ACTION, serializer_class=VerifyAccountSerializer)
    def verify(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        services.user_verify_email(**serializer.validated_data)
        return Response(
            {"message": _("¡Cuenta verificada! Ya puedes compartir viajes.")},
        )

    @extend_schema(responses=UserSerializer)
    @action(detail=True, methods=["put", "patch"], serializer_class=ProfileSerializer)
    def profile(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = self.get_serializer(
            data=request.data,
            partial=request.method == "PATCH",
        )
        serializer.is_valid(raise_exception=True)
        user.profile = services.profile_update(user=user, **serializer.validated_data)
        return Response(
            UserSerializer(user, context=self.get_serializer_context()).data,
        )
