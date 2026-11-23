import pytest
from django.core.exceptions import ValidationError

from core.models import Service, SiteConfig, generate_calendar_token


@pytest.mark.django_db
def test_site_config_is_singleton():
    first = SiteConfig.get_solo()
    second = SiteConfig.get_solo()

    assert first.pk == second.pk
    assert SiteConfig.objects.count() == 1


def test_each_token_is_different():
    first_token = generate_calendar_token()
    second_token = generate_calendar_token()

    assert first_token != second_token


@pytest.mark.django_db
def test_services_sorted_by_order():
    Service.objects.create(
        name="Custom kitchens",
        description="Custom kitchen cabinets made from panels and solid wood.",
        price_from="from 2,500 PLN / m",
        order=2,
    )
    Service.objects.create(
        name="Built-in wardrobes",
        description="Wardrobes and dressing rooms fitted to your space.",
        price_from="from 1,800 PLN / m",
        order=1,
    )

    names = list(Service.objects.values_list("name", flat=True))

    assert names == ["Built-in wardrobes", "Custom kitchens"]


@pytest.mark.parametrize("number", ["48600000000", "600000000"])
def test_whatsapp_number_accepts_digits_only(number):
    field = SiteConfig._meta.get_field("whatsapp_number")

    field.run_validators(number)


@pytest.mark.parametrize(
    "number",
    ["+48600000000", "48 600 000 000", "48600-000-000", "12345678", "abc"],
)
def test_whatsapp_number_rejects_invalid(number):
    field = SiteConfig._meta.get_field("whatsapp_number")

    with pytest.raises(ValidationError):
        field.run_validators(number)
