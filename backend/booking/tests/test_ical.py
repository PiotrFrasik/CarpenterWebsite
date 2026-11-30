from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from booking.ical import calendar_bytes, inquiry_event
from booking.models import Inquiry

# Monday 9:30 in Poland = 8:30 UTC (winter time).
SLOT = datetime(2026, 11, 30, 9, 30, tzinfo=ZoneInfo("Europe/Warsaw"))


def make_inquiry(slot_start=SLOT, **fields):
    data = {
        "name": "John Smith",
        "phone": "+48 600 000 000",
        "email": "client@example.com",
        "category": Inquiry.Category.KITCHEN,
        "slot_start": slot_start,
    }
    data.update(fields)
    return Inquiry.objects.create(**data)


def test_event_times_in_utc(db):
    event = inquiry_event(make_inquiry(), 60, "Pomiar")

    assert event["DTSTART"].dt == datetime(2026, 11, 30, 8, 30, tzinfo=UTC)
    assert event["DTEND"].dt == datetime(2026, 11, 30, 9, 30, tzinfo=UTC)
    # "Z" at the end = UTC
    assert b"DTSTART:20261130T083000Z" in event.to_ical()


def test_uid_uses_from_email_domain(db, settings):
    settings.DEFAULT_FROM_EMAIL = "Carpenter <contact@carpenter.example>"
    inquiry = make_inquiry()

    event = inquiry_event(inquiry, 60, "Pomiar")

    assert event["UID"] == f"inquiry-{inquiry.pk}@carpenter.example"


def test_event_with_town_has_location(db):
    event = inquiry_event(make_inquiry(town="Kraków"), 60, "Pomiar")

    assert event["LOCATION"] == "Kraków"


def test_event_without_town_has_no_location(db):
    event = inquiry_event(make_inquiry(), 60, "Pomiar")

    assert "LOCATION" not in event


def test_calendar_contains_header_and_all_events(db):
    events = [
        inquiry_event(make_inquiry(), 60, "Pomiar 1"),
        inquiry_event(
            make_inquiry(slot_start=datetime(2026, 12, 1, 8, 0, tzinfo=UTC)),
            60,
            "Pomiar 2",
        ),
    ]

    ics = calendar_bytes(events)

    assert b"PRODID:" in ics
    assert ics.count(b"BEGIN:VEVENT") == 2
