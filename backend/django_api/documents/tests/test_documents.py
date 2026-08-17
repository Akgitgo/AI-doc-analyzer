from unittest.mock import patch

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from projects.models import Project

pytestmark = pytest.mark.django_db


@pytest.fixture
def auth_client(django_user_model):
    user = django_user_model.objects.create_user(
        username="uploader", email="uploader@example.com", password="pw12345678"
    )
    client = APIClient()
    client.force_authenticate(user=user)
    return client, user


@patch("documents.views.run_document_pipeline.delay")
def test_upload_document_triggers_pipeline(mock_delay, auth_client):
    client, user = auth_client
    project = Project.objects.create(name="Invoices", owner=user)

    fake_pdf = SimpleUploadedFile("invoice.pdf", b"%PDF-1.4 fake content", content_type="application/pdf")
    resp = client.post(
        reverse("document-list"),
        {"project": str(project.id), "file": fake_pdf},
        format="multipart",
    )
    assert resp.status_code == status.HTTP_201_CREATED
    assert resp.data["status"] == "uploaded"
    mock_delay.assert_called_once()


def test_upload_rejects_disallowed_extension(auth_client):
    client, user = auth_client
    project = Project.objects.create(name="Invoices", owner=user)
    bad_file = SimpleUploadedFile("virus.exe", b"MZ", content_type="application/octet-stream")
    resp = client.post(
        reverse("document-list"),
        {"project": str(project.id), "file": bad_file},
        format="multipart",
    )
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
