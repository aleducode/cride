"""Single registry of every API route. New viewsets are registered here."""

from rest_framework.routers import DefaultRouter

from cride.circles.views import CircleViewSet
from cride.circles.views import MembershipViewSet
from cride.rides.views import RideViewSet
from cride.users.views import UserViewSet

CIRCLE_PREFIX = r"circles/(?P<slug_name>[-\w]+)"

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("circles", CircleViewSet, basename="circle")
router.register(rf"{CIRCLE_PREFIX}/members", MembershipViewSet, basename="membership")
router.register(rf"{CIRCLE_PREFIX}/rides", RideViewSet, basename="ride")

app_name = "api"
urlpatterns = router.urls
