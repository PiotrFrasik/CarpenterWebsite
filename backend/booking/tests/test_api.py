from datetime import UTC, datetime, time, timedelta
from zoneinfo import ZoneInfo

import pytest
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.mail import EmailMessage
from django.urls import reverse
from django.utils import timezone
from icalendar import Calendar

from booking.models import Inquiry, ScheduleSettings, WorkingHours
from core.models import SiteConfig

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
    assert len(mail.outbox) == 0


def test_inquiry_with_pdf_returns_201(client, db):
    pdf = SimpleUploadedFile(
        "offer.pdf", b"%PDF-1.4 test", content_type="application/pdf"
    )
    response = client.post(reverse("inquiries"), {**VALID, "attachment": pdf})

    assert response.status_code == 201


def test_inquiry_too_big_attachment_returns_400(client, db):
    # 1 byte over the limit
    pdf = SimpleUploadedFile(
        "offer.pdf", b"x" * (15 * 1024 * 1024 + 1), content_type="application/pdf"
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


# --- POST /api/inquiries/: emails ---


@pytest.fixture
def site_config(db):
    config = SiteConfig.get_solo()
    config.company_name = "Carpenter Company"
    config.email = "carpenter@example.com"
    config.save()
    return config


def test_inquiry_sends_owner_email_returns_201(client, site_config):
    response = client.post(reverse("inquiries"), VALID)

    assert response.status_code == 201
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [site_config.email]
    assert mail.outbox[0].reply_to == []
    assert "John Smith" in mail.outbox[0].subject


def test_inquiry_with_email_sends_two_emails_returns_201(client, site_config):
    email = "jan@example.com"
    response = client.post(reverse("inquiries"), {**VALID, "email": email})

    assert response.status_code == 201
    assert len(mail.outbox) == 2
    assert mail.outbox[0].to == [site_config.email]
    assert mail.outbox[0].reply_to == [email]

    assert mail.outbox[1].to == [email]
    assert mail.outbox[1].reply_to == [site_config.email]
    # no slot, so no .ics
    assert mail.outbox[1].attachments == []


def test_inquiry_with_slot_attaches_ics_returns_201(client, site_config, monday_hours):
    email = "jan@example.com"
    slot_start = "2026-11-30T09:30:00+01:00"
    response = client.post(
        reverse("inquiries"), {**VALID, "email": email, "slot_start": slot_start}
    )

    assert response.status_code == 201
    assert len(mail.outbox) == 2
    assert mail.outbox[0].to == [site_config.email]
    assert mail.outbox[0].reply_to == [email]

    assert mail.outbox[1].to == [email]
    assert mail.outbox[1].reply_to == [site_config.email]
    assert mail.outbox[1].attachments[0].filename == "pomiar.ics"
    assert mail.outbox[1].attachments[0].mimetype == "text/calendar"
    assert "DTSTART:20261130T083000Z" in mail.outbox[1].attachments[0].content


def test_inquiry_with_pdf_attaches_file_returns_201(client, site_config):
    pdf = SimpleUploadedFile(
        "offer.pdf", b"%PDF-1.4 test", content_type="application/pdf"
    )
    response = client.post(reverse("inquiries"), {**VALID, "attachment": pdf})

    assert response.status_code == 201
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [site_config.email]
    assert mail.outbox[0].reply_to == []
    assert mail.outbox[0].attachments[0].filename == "offer.pdf"
    assert mail.outbox[0].attachments[0].mimetype == "application/pdf"
    assert mail.outbox[0].attachments[0].content == b"%PDF-1.4 test"


def test_inquiry_without_site_email_returns_201(client, db, caplog):
    response = client.post(reverse("inquiries"), VALID)

    assert response.status_code == 201
    assert len(mail.outbox) == 0
    assert "Owner email skipped" in caplog.text


def test_inquiry_name_with_newline_returns_201(client, site_config):
    name = "Jan\nKowalski"
    response = client.post(reverse("inquiries"), {**VALID, "name": name})

    assert response.status_code == 201
    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == [site_config.email]
    assert mail.outbox[0].reply_to == []
    assert "\n" not in mail.outbox[0].subject


def fail(*args, **kwargs):
    # Simulates an SMTP outage.
    raise OSError("SMTP down")


def test_inquiry_email_failure_returns_201(client, site_config, monkeypatch, caplog):
    monkeypatch.setattr(EmailMessage, "send", fail)

    response = client.post(reverse("inquiries"), VALID)

    assert response.status_code == 201
    assert Inquiry.objects.count() == 1
    assert len(mail.outbox) == 0
    assert "Owner email failed" in caplog.text


# --- GET /calendar/<token>.ics ---


def make_inquiry(slot_start=None, status=Inquiry.Status.NEW):
    return Inquiry.objects.create(
        name="John Smith",
        phone="+48 600 000 000",
        email="carpenter@example.com",
        category=Inquiry.Category.KITCHEN,
        slot_start=slot_start,
        status=status,
    )


def test_calendar_feed_valid_token_returns_200(client, site_config):
    response = client.get(reverse("calendar_feed", args=[site_config.calendar_token]))

    assert response.status_code == 200
    assert response.headers["Content-Type"] == "text/calendar; charset=utf-8"
    assert b"BEGIN:VCALENDAR" in response.content


def test_calendar_feed_wrong_token_returns_404(client, site_config):
    response = client.get(reverse("calendar_feed", args=["wrong token"]))

    assert response.status_code == 404


def test_calendar_feed_non_ascii_token_returns_404(client, site_config):
    response = client.get(reverse("calendar_feed", args=["żółw"]))

    assert response.status_code == 404


def test_calendar_feed_active_inquiry_returns_200(client, site_config):
    slot = datetime(2026, 11, 30, 9, 30, tzinfo=ZoneInfo("Europe/Warsaw"))
    inquiry = make_inquiry(slot)

    response = client.get(reverse("calendar_feed", args=[site_config.calendar_token]))

    assert response.status_code == 200
    events = list(Calendar.from_ical(response.content).walk("VEVENT"))
    assert len(events) == 1
    assert str(events[0]["UID"]).startswith(f"inquiry-{inquiry.pk}@")
    assert "John Smith" in str(events[0]["SUMMARY"])
    # 9:30 in Warsaw is 8:30 UTC.
    assert events[0]["DTSTART"].dt == datetime(2026, 11, 30, 8, 30, tzinfo=UTC)
    assert b"DTSTART:20261130T083000Z" in response.content


def test_calendar_feed_skips_inactive_inquiries_returns_200(client, site_config):
    slot = datetime(2026, 11, 30, 9, 30, tzinfo=ZoneInfo("Europe/Warsaw"))

    # The feed keeps the last 30 days; 31 days ago is just past that limit.
    month_ago = NOW - timedelta(days=31)

    make_inquiry()
    make_inquiry(slot, status=Inquiry.Status.CLOSED)
    make_inquiry(month_ago)
    # Control: proves the feed is not just always empty.
    active = make_inquiry(slot)

    response = client.get(reverse("calendar_feed", args=[site_config.calendar_token]))

    assert response.status_code == 200
    events = list(Calendar.from_ical(response.content).walk("VEVENT"))
    assert len(events) == 1
    assert str(events[0]["UID"]).startswith(f"inquiry-{active.pk}@")


def test_calendar_feed_has_calendar_name_returns_200(client, site_config):
    response = client.get(reverse("calendar_feed", args=[site_config.calendar_token]))
    assert response.status_code == 200
    calendar = Calendar.from_ical(response.content)
    assert calendar["x-wr-calname"] == f"Pomiary - {site_config.company_name}"


def test_calendar_feed_query_count_returns_200(
    client, site_config, django_assert_num_queries
):
    slot = datetime(2026, 11, 30, 9, 30, tzinfo=ZoneInfo("Europe/Warsaw"))

    make_inquiry(slot)
    make_inquiry(slot + timedelta(days=1))
    make_inquiry(slot + timedelta(days=2))

    ScheduleSettings.get_solo()
    with django_assert_num_queries(3):
        response = client.get(
            reverse("calendar_feed", args=[site_config.calendar_token])
        )

    assert response.status_code == 200
    events = list(Calendar.from_ical(response.content).walk("VEVENT"))
    assert len(events) == 3
