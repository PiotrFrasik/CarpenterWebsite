import pytest
from django.urls import reverse

from core.models import Service, SiteConfig

# Exact keys from the API contract; any extra key would be a data leak.
SITE_CONFIG_FIELDS = {
    "company_name",
    "phone",
    "whatsapp_number",
    "whatsapp_message",
    "email",
    "address",
    "opening_hours",
    "about_title",
    "about_text",
    "materials_text",
    "facebook_url",
    "instagram_url",
    "google_maps_url",
    "nip",
    "theme",
    "demo_mode",
    "hero_image",
    "owner_photo",
    "projects_count",
    "warranty_years",
}


@pytest.fixture
def site_config(db):
    return SiteConfig.objects.create(
        company_name="Test Carpentry",
        phone="600000000",
        address="Test Street 1",
        opening_hours="Mon-Fri 9:00-17:00",
        about_title="About us",
        nip="1234567890",
        whatsapp_number="48600000000",
        whatsapp_message="Hello, how can we help?",
        about_text="We create custom furniture.",
        materials_text="Wood and plywood.",
        email="test@example.com",
        facebook_url="https://facebook.com/test",
        instagram_url="https://instagram.com/test",
        google_maps_url="https://maps.google.com/?q=test",
        theme=SiteConfig.Theme.SCANDINAVIAN,
        demo_mode=False,
    )


def test_site_config_contract_fields_returns_200(client, site_config):
    response = client.get(reverse("site-config"))

    assert response.status_code == 200
    assert set(response.json()) == SITE_CONFIG_FIELDS


def test_site_config_hides_calendar_token_returns_200(client, site_config):
    response = client.get(reverse("site-config"))

    assert response.status_code == 200
    assert "calendar_token" not in set(response.json())


def test_site_config_without_photos_returns_null_returns_200(client, site_config):
    response = client.get(reverse("site-config"))

    assert response.status_code == 200
    data = response.json()
    assert data["hero_image"] is None
    assert data["owner_photo"] is None


def test_site_config_photos_are_webp_returns_200(client, site_config, make_image):
    site_config.hero_image = make_image("hero.jpg")
    site_config.owner_photo = make_image("owner.jpg")
    site_config.save()

    response = client.get(reverse("site-config"))

    assert response.status_code == 200
    data = response.json()
    assert data["hero_image"].endswith(".webp")
    assert data["owner_photo"].endswith(".webp")


# Empty trust bar fields: the frontend hides them ("" and null in the contract).
def test_site_config_empty_trust_bar_returns_200(client, site_config):
    response = client.get(reverse("site-config"))

    assert response.status_code == 200
    data = response.json()
    assert data["projects_count"] == ""
    assert data["warranty_years"] is None


# Fresh install: get_solo() creates an empty row, so no 404.
def test_site_config_without_config_returns_200(client, db):
    response = client.get(reverse("site-config"))

    assert response.status_code == 200


def test_services_only_active_returns_200(client, db):
    Service.objects.create(
        name="Test Carpentry",
        description="We create custom furniture.",
        price_from=120,
        order=1,
    )

    Service.objects.create(
        name="Test Carpentry 2",
        description="We create custom furniture.",
        price_from=20,
        order=1,
        is_active=False,
    )

    response = client.get(reverse("services"))

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_services_sorted_by_order_returns_200(client, db):
    Service.objects.create(name="Second", description="Desc", price_from="200", order=2)
    Service.objects.create(name="First", description="Desc", price_from="100", order=1)

    response = client.get(reverse("services"))

    assert response.status_code == 200
    assert [s["name"] for s in response.json()] == ["First", "Second"]


def test_services_only_three_fields_returns_200(client, db):
    Service.objects.create(
        name="Test Carpentry",
        description="We create custom furniture.",
        price_from=120,
        order=1,
    )

    response = client.get(reverse("services"))

    assert response.status_code == 200
    assert set(response.json()[0]) == {"name", "description", "price_from"}
