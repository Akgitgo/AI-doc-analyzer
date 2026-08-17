import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient()


def test_register_and_login(client):
    register_url = reverse("register")
    payload = {
        "username": "jdoe",
        "email": "jdoe@example.com",
        "password": "StrongPass123!",
        "first_name": "Jane",
        "last_name": "Doe",
    }
    resp = client.post(register_url, payload, format="json")
    assert resp.status_code == status.HTTP_201_CREATED

    login_url = reverse("login")
    resp = client.post(
        login_url, {"username": "jdoe", "password": "StrongPass123!"}, format="json"
    )
    assert resp.status_code == status.HTTP_200_OK
    assert "access" in resp.data
    assert resp.data["user"]["email"] == "jdoe@example.com"


def test_me_requires_auth(client):
    resp = client.get(reverse("me"))
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED


def test_me_returns_profile(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="alice", email="alice@example.com", password="pw12345678"
    )
    client.force_authenticate(user=user)
    resp = client.get(reverse("me"))
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["username"] == "alice"
