"""Circles: access control, invitations and limits."""

import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext

from cride.circles.models import Invitation
from cride.circles.models import Membership
from cride.circles.tests.factories import CircleFactory
from cride.circles.tests.factories import InvitationFactory
from cride.circles.tests.factories import MembershipFactory
from cride.users.tests.factories import UserFactory

pytestmark = pytest.mark.django_db


def members_url(circle, suffix=""):
    return f"/api/circles/{circle.slug_name}/members/{suffix}"


def test_founder_is_admin_with_invitations(api):
    user = UserFactory()
    payload = {"name": "Ciencias", "slug_name": "ciencias", "about": "Estudiantes"}
    response = api(user).post("/api/circles/", payload)
    assert response.status_code == 201, response.data
    membership = Membership.objects.get(user=user)
    assert membership.is_admin
    assert membership.remaining_invitations == 10


def test_only_admins_update_a_circle(api):
    member = MembershipFactory()
    admin = MembershipFactory(circle=member.circle, is_admin=True)
    url = f"/api/circles/{member.circle.slug_name}/"
    assert api(member.user).patch(url, {"name": "X"}).status_code == 403
    assert api(admin.user).patch(url, {"name": "X"}).status_code == 200


def test_joining_uses_the_code_once_and_does_not_grant_admin(api):
    issuer = MembershipFactory(remaining_invitations=2)
    invitation = InvitationFactory(circle=issuer.circle, issued_by=issuer.user)
    url, payload = members_url(issuer.circle), {"invitation_code": invitation.code}

    response = api(UserFactory()).post(url, payload)
    assert response.status_code == 201, response.data
    assert response.data["is_admin"] is False
    issuer.refresh_from_db()
    assert (issuer.used_invitations, issuer.remaining_invitations) == (1, 1)

    reused = api(UserFactory()).post(url, payload)
    assert (reused.status_code, reused.data["code"]) == (400, "invitation_invalid")


def test_code_of_another_circle_is_rejected(api):
    response = api(UserFactory()).post(
        members_url(CircleFactory()),
        {"invitation_code": InvitationFactory().code},
    )
    assert response.data["code"] == "invitation_invalid"


def test_full_circle_rejects_new_members(api):
    issuer = MembershipFactory(circle__is_limited=True, circle__members_limit=1)
    invitation = InvitationFactory(circle=issuer.circle, issued_by=issuer.user)
    response = api(UserFactory()).post(
        members_url(issuer.circle),
        {"invitation_code": invitation.code},
    )
    assert response.data["code"] == "circle_full"


def test_outsiders_cannot_see_members(api):
    member = MembershipFactory()
    assert api(UserFactory()).get(members_url(member.circle)).status_code == 403
    assert api().get(members_url(member.circle)).status_code == 401


@pytest.mark.parametrize(
    ("actor", "status"),
    [("peer", 403), ("admin", 204), ("self", 204)],
)
def test_who_can_remove_a_member(api, actor, status):
    target = MembershipFactory()
    actors = {
        "self": target,
        "peer": MembershipFactory(circle=target.circle),
        "admin": MembershipFactory(circle=target.circle, is_admin=True),
    }
    url = members_url(target.circle, f"{target.user.username}/")
    assert api(actors[actor].user).delete(url).status_code == status
    target.refresh_from_db()
    assert target.is_active is (status == 403)


def test_invitations_fill_the_quota_once_and_are_private(api):
    member = MembershipFactory(remaining_invitations=3)
    url = members_url(member.circle, f"{member.user.username}/invitations/")
    first = api(member.user).get(url)
    assert len(first.data["invitations"]) == 3
    assert set(api(member.user).get(url).data["invitations"]) == set(
        first.data["invitations"],
    )
    assert Invitation.objects.count() == 3

    peer = MembershipFactory(circle=member.circle)
    assert api(peer.user).get(url).status_code == 403


def test_public_list_hides_private_circles_and_has_no_duplicates(api):
    circle = CircleFactory()
    MembershipFactory.create_batch(3, circle=circle)
    CircleFactory(is_public=False)
    response = api(UserFactory()).get("/api/circles/")
    assert [row["slug_name"] for row in response.data["results"]] == [circle.slug_name]


def test_limit_can_be_changed_and_removed(api):
    admin = MembershipFactory(
        is_admin=True,
        circle__is_limited=True,
        circle__members_limit=20,
    )
    client, url = api(admin.user), f"/api/circles/{admin.circle.slug_name}/"
    assert client.patch(url, {"members_limit": 30}).data["members_limit"] == 30
    assert client.patch(url, {"is_limited": False}).data["members_limit"] == 0
    assert client.patch(url, {"is_limited": True}).status_code == 400


def test_member_list_queries_are_constant(api):
    member = MembershipFactory()

    def count_queries():
        with CaptureQueriesContext(connection) as queries:
            assert api(member.user).get(members_url(member.circle)).status_code == 200
        return len(queries)

    one = count_queries()
    MembershipFactory.create_batch(20, circle=member.circle, invited_by=member.user)
    assert count_queries() == one
    assert one <= 10
