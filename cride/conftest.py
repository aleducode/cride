"""Shared fixtures."""

import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api():
    """Client factory: ``api(user)`` is authenticated, ``api()`` is anonymous."""

    def build(user=None):
        client = APIClient()
        client.force_authenticate(user)
        return client

    return build
