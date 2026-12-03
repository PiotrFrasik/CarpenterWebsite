"""The inquiry form end to end: a visitor fills it in the browser, the page
sends it to POST /api/inquiries/ and the inquiry lands in the database."""

from datetime import datetime, time

import pytest
from playwright.sync_api import expect

from booking.models import Inquiry, WorkingHours

from .conftest import SITE_URL


@pytest.fixture
def working_hours(transactional_db):
    # Every day 8:00-12:00, so there are free slots whatever day the tests run.
    for weekday in range(7):
        WorkingHours.objects.create(weekday=weekday, start=time(8), end=time(12))


def fill_form(page):
    page.goto(SITE_URL)
    form = page.locator("#inquiry-form")
    form.get_by_label("Imię i nazwisko").fill("Anna Nowak")
    form.get_by_label("Telefon").fill("600 100 200")
    form.get_by_label("E-mail").fill("anna@example.com")
    form.get_by_label("Miejscowość").fill("Łódź")
    form.get_by_label("Czego dotyczy zlecenie?").select_option("kitchen")
    form.get_by_label("Opis i przybliżone wymiary").fill("Kuchnia w L, 3 × 2,4 m.")
    form.get_by_label("Zgadzam się").check()
    return form


def pick_first_slot(page):
    """Clicks the first free hour; returns it, e.g. "2026-12-03T08:00:00+01:00"."""
    page.locator("#slot-hours .slot").first.click()
    return page.locator("#slot-start").input_value()


def submit(form):
    form.get_by_role("button", name="Wyślij zapytanie").click()


def test_inquiry_with_slot_and_photo_is_saved(page, working_hours, make_image):
    form = fill_form(page)
    slot_start = pick_first_slot(page)
    photo = make_image("szkic.jpg", size=(40, 30))
    form.get_by_label("Zdjęcie lub szkic").set_input_files(
        files=[{"name": photo.name, "mimeType": "image/jpeg", "buffer": photo.read()}]
    )
    submit(form)

    expect(page.locator("#form-status")).to_contain_text("Zgłoszenie zostało wysłane")
    inquiry = Inquiry.objects.get()
    assert inquiry.name == "Anna Nowak"
    assert inquiry.phone == "600 100 200"
    assert inquiry.email == "anna@example.com"
    assert inquiry.town == "Łódź"
    assert inquiry.category == Inquiry.Category.KITCHEN
    assert inquiry.description == "Kuchnia w L, 3 × 2,4 m."
    assert inquiry.slot_start == datetime.fromisoformat(slot_start)
    assert inquiry.gdpr_consent is True
    # The form is cleared and the booked slot is no longer offered.
    expect(form.get_by_label("Imię i nazwisko")).to_have_value("")
    expect(page.locator(f'#slot-hours input[value="{slot_start}"]')).to_have_count(0)


def test_slot_taken_meanwhile_shows_error_and_saves_nothing(page, working_hours):
    form = fill_form(page)
    slot_start = pick_first_slot(page)
    # Someone else books the same slot while this visitor is still typing.
    Inquiry.objects.create(
        name="Ktoś inny",
        phone="600000000",
        category=Inquiry.Category.OTHER,
        slot_start=datetime.fromisoformat(slot_start),
        gdpr_consent=True,
    )
    submit(form)

    expect(page.locator("#error-slot_start")).to_contain_text("został właśnie zajęty")
    assert Inquiry.objects.count() == 1
    # The slot list is reloaded without the taken slot; the typed data stays.
    expect(page.locator(f'#slot-hours input[value="{slot_start}"]')).to_have_count(0)
    expect(form.get_by_label("Imię i nazwisko")).to_have_value("Anna Nowak")


def test_api_error_is_shown_next_to_the_field(page, transactional_db):
    form = fill_form(page)
    # The browser accepts "anna@example" as an e-mail address, Django does not.
    form.get_by_label("E-mail").fill("anna@example")
    submit(form)

    email = form.get_by_label("E-mail")
    expect(page.locator("#error-email")).to_be_visible()
    expect(email).to_have_attribute("aria-invalid", "true")
    expect(email).to_be_focused()
    assert not Inquiry.objects.exists()
