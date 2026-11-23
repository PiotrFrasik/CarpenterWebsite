import pytest
from django.urls import reverse


def test_admin_login_page_returns_200(client):
    response = client.get(reverse("admin:login"))
    assert response.status_code == 200


@pytest.mark.django_db
def test_admin_client_page_returns_200(admin_client):
    response = admin_client.get(reverse("admin:index"))
    assert response.status_code == 200
