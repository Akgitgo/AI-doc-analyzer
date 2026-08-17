import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db


@pytest.fixture
def auth_client(django_user_model):
    user = django_user_model.objects.create_user(
        username="owner", email="owner@example.com", password="pw12345678"
    )
    client = APIClient()
    client.force_authenticate(user=user)
    return client, user


def test_create_and_list_project(auth_client):
    client, user = auth_client
    resp = client.post(reverse("project-list"), {"name": "Contracts 2026"}, format="json")
    assert resp.status_code == status.HTTP_201_CREATED
    assert resp.data["owner_username"] == user.username

    resp = client.get(reverse("project-list"))
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["count"] == 1


def test_user_cannot_see_others_projects(auth_client, django_user_model):
    client, user = auth_client
    other = django_user_model.objects.create_user(
        username="other", email="other@example.com", password="pw12345678"
    )
    from projects.models import Project

    Project.objects.create(name="Not yours", owner=other)
    resp = client.get(reverse("project-list"))
    assert resp.data["count"] == 0
