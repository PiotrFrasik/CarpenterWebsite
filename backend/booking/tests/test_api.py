from datetime import datetime, time
from zoneinfo import ZoneInfo

import pytest
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from booking.models import Inquiry, WorkingHours

NOW = datetime(2026, 11, 27, 12, 0, tzinfo=ZoneInfo("Europe/Warsaw"))  # Friday


@pytest.fixture(autouse=True)
def fixed_now(monkeypatch):
    cache.clear()
    monkeypatch.setattr(timezone, "now", lambda: NOW)


# --- GET /api/slots/ ---


def test_slots_without_working_hours_returns_200(client, db):

    response = client.get(reverse("slots"))

    assert response.status_code == 200
    assert response.json() == []


def test_slots_for_7_days_one_monday_returns_200(client, db):
    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(9),
        end=time(11, 30),
    )

    response = client.get(reverse("slots"), {"days": 7})

    assert response.status_code == 200
    # ScheduleSettings with slot_minutes=60, buffer_minutes=30
    assert len(response.json()) == 2


@pytest.mark.parametrize(
    ("params", "key"),
    [
        ({"from": "abc"}, "from"),
        ({"days": "abc"}, "days"),
        ({"days": "0"}, "days"),
    ],
)
def test_slots_with_invalid_params_returns_400(client, db, params, key):
    response = client.get(reverse("slots"), params)

    assert response.status_code == 400
    assert key in response.json()


def test_slots_huge_days_capped_to_14_days_returns_200(client, db):
    """Limit is for 14 days as default, return 4 slots, 2 slots per day"""
    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(9),
        end=time(11, 30),
    )

    response = client.get(reverse("slots"), {"days": 99999999999})
    assert response.status_code == 200

    assert len(response.json()) == 4


def test_slots_from_year_9999_returns_200(client, db):
    response = client.get(reverse("slots"), {"from": "9999-12-31"})
    assert response.status_code == 200
    assert response.json() == []


def test_slots_from_the_past_start_today_returns_200(client, db):
    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(9),
        end=time(11, 30),
    )

    response = client.get(reverse("slots"), {"days": 30, "from": "2026-11-16"})
    assert response.status_code == 200

    assert len(response.json()) == 4


# --- POST /api/inquiries/ ---

# Minimal valid form data. In tests change one field: {**VALID, "phone": ""}.
VALID = {
    "name": "John Smith",
    "phone": "+48 600 000 000",
    "category": "kitchen",
    "gdpr_consent": "true",
    "website": "",
}


@pytest.fixture
def monday_hours(db):
    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(8),
        end=time(12),
    )


def test_inquiry_valid_returns_201(client, db):
    response = client.post(reverse("inquiries"), VALID)

    assert response.status_code == 201

    inquiry = Inquiry.objects.get()
    assert response.json() == {"id": inquiry.id}


def test_inquiry_with_free_slot_returns_201(client, monday_hours):
    response = client.post(
        reverse("inquiries"), {**VALID, "slot_start": "2026-11-30T09:30:00+01:00"}
    )

    assert response.status_code == 201
    inquiry = Inquiry.objects.get()
    assert inquiry.slot_start == datetime(
        2026, 11, 30, 9, 30, tzinfo=ZoneInfo("Europe/Warsaw")
    )


@pytest.mark.parametrize("field", ["name", "phone", "category"])
def test_inquiry_missing_required_field_returns_400(client, db, field):

    data = {k: v for k, v in VALID.items() if k != field}

    response = client.post(reverse("inquiries"), data)

    assert response.status_code == 400
    assert field in response.json()


def test_inquiry_without_consent_returns_400(client, db):
    response = client.post(reverse("inquiries"), {**VALID, "gdpr_consent": "false"})

    assert response.status_code == 400
    assert "gdpr_consent" in response.json()


def test_inquiry_invalid_slot_returns_400(client, monday_hours):
    # 10:15 is not a slot start (8:00, 9:30, 11:00)
    response = client.post(
        reverse("inquiries"), {**VALID, "slot_start": "2026-11-30T10:15:00+01:00"}
    )

    assert response.status_code == 400
    assert "slot_start" in response.json()


def test_inquiry_taken_slot_returns_409(client, monday_hours):
    response = client.post(
        reverse("inquiries"), {**VALID, "slot_start": "2026-11-30T09:30:00+01:00"}
    )

    assert response.status_code == 201

    inquiry = Inquiry.objects.get()
    assert inquiry.slot_start == datetime(
        2026, 11, 30, 9, 30, tzinfo=ZoneInfo("Europe/Warsaw")
    )

    response = client.post(
        reverse("inquiries"), {**VALID, "slot_start": "2026-11-30T09:30:00+01:00"}
    )
    assert response.status_code == 409
    assert Inquiry.objects.count() == 1


def test_inquiry_slot_of_closed_inquiry_returns_201(client, monday_hours):
    response = client.post(
        reverse("inquiries"), {**VALID, "slot_start": "2026-11-30T09:30:00+01:00"}
    )

    assert response.status_code == 201

    inquiry = Inquiry.objects.get()
    inquiry.status = Inquiry.Status.CLOSED
    inquiry.save()

    response = client.post(
        reverse("inquiries"), {**VALID, "slot_start": "2026-11-30T09:30:00+01:00"}
    )

    assert response.status_code == 201


def test_inquiry_honeypot_returns_201(client, db):
    response = client.post(reverse("inquiries"), {**VALID, "website": "spam"})

    assert response.status_code == 201
    assert Inquiry.objects.count() == 0


def test_inquiry_with_pdf_returns_201(client, db):
    pdf = SimpleUploadedFile(
        "offer.pdf", b"%PDF-1.4 test", content_type="application/pdf"
    )
    response = client.post(reverse("inquiries"), {**VALID, "attachment": pdf})

    assert response.status_code == 201


def test_inquiry_too_big_attachment_returns_400(client, db):
    # 1 byte over the limit
    pdf = SimpleUploadedFile(
        "offer.pdf", b"x" * (5 * 1024 * 1024 + 1), content_type="application/pdf"
    )
    response = client.post(reverse("inquiries"), {**VALID, "attachment": pdf})

    assert response.status_code == 400
    assert "attachment" in response.json()


def test_inquiry_wrong_attachment_type_returns_400(client, db):
    txt = SimpleUploadedFile("notex.txt", b"%text", content_type="text/plain")
    response = client.post(reverse("inquiries"), {**VALID, "attachment": txt})

    assert "attachment" in response.json()
    assert response.status_code == 400


def test_inquiry_too_many_requests_returns_429(client, db):
    for _ in range(6):
        response = client.post(reverse("inquiries"), VALID)

    assert response.status_code == 429
