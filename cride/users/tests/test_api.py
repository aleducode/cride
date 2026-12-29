"""Accounts: sign up, verification, login and ownership."""

import re

import pytest

from cride.users.models import User
from cride.users.tests.factories import UserFactory

pytestmark = pytest.mark.django_db

SIGNUP = {
    "email": "ana@example.com",
    "username": "ana-ruiz",
    "phone_number": "+525512345678",
    "first_name": "Ana",
    "last_name": "Ruiz",
    "password": "carpool-2027",
    "password_confirmation": "carpool-2027",
}
CREDENTIALS = {"email": SIGNUP["email"], "password": SIGNUP["password"]}


def test_signup_verify_and_login(api, mailoutbox, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        response = api().post("/api/users/signup/", SIGNUP)
    assert response.status_code == 201, response.data
    assert response.data["profile"]["reputation"] == 5.0
    assert "password" not in response.data

    login = api().post("/api/users/login/", CREDENTIALS)
    assert (login.status_code, login.data["code"]) == (400, "user_not_verified")

    token = re.search(r"^\S+:\S+$", mailoutbox[0].body, re.MULTILINE)[0]
    assert api().post("/api/users/verify/", {"token": token}).status_code == 200

    login = api().post("/api/users/login/", CREDENTIALS)
    assert login.status_code == 201
    client = api()
    client.credentials(HTTP_AUTHORIZATION=f"Token {login.data['access_token']}")
    assert client.get("/api/users/ana-ruiz/").data["user"]["email"] == SIGNUP["email"]


def test_tampered_token_does_not_verify(api):
    user = UserFactory(is_verified=False)
    response = api().post("/api/users/verify/", {"token": "forged:token:value"})
    assert (response.status_code, response.data["code"]) == (400, "token_invalid")
    user.refresh_from_db()
    assert not user.is_verified


def test_weak_password_is_rejected(api):
    weak = {"password": "12345678", "password_confirmation": "12345678"}
    response = api().post("/api/users/signup/", {**SIGNUP, **weak})
    assert response.status_code == 400
    assert not User.objects.exists()


@pytest.mark.parametrize(
    ("method", "suffix"),
    [("get", ""), ("patch", ""), ("put", ""), ("patch", "profile/")],
)
def test_other_accounts_are_off_limits(api, method, suffix):
    victim = UserFactory(first_name="Original")
    url = f"/api/users/{victim.username}/{suffix}"
    response = getattr(api(UserFactory()), method)(url, {"first_name": "Hacked"})
    assert response.status_code == 403
    victim.refresh_from_db()
    assert victim.first_name == "Original"


def test_owner_updates_account_but_not_the_verified_email(api):
    user = UserFactory()
    payload = {"first_name": "Nueva", "email": "other@example.com"}
    response = api(user).patch(f"/api/users/{user.username}/", payload)
    assert response.status_code == 200
    assert response.data["first_name"] == "Nueva"
    assert response.data["email"] == user.email


def test_profile_update_works_without_existing_profile(api):
    user = UserFactory(profile=None)
    response = api(user).patch(
        f"/api/users/{user.username}/profile/",
        {"biography": "Hola"},
    )
    assert response.status_code == 200, response.data
    assert response.data["profile"]["biography"] == "Hola"
