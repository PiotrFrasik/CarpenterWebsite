from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from booking.models import BlockedDay, Inquiry, ScheduleSettings, WorkingHours
from booking.slots import get_free_slots

NOW = datetime(2026, 11, 27, 12, 0, tzinfo=ZoneInfo("Europe/Warsaw"))  # Friday
MONDAY = date(2026, 11, 30)


def starts(slots):
    """Return each slot's start time formatted as HH:MM."""
    return [start.strftime("%H:%M") for start, end in slots]


def test_slots_with_break(db):
    # Defaults: 60 min slot + 30 min break, so a new slot starts every 90 min.
    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(8),
        end=time(12),
    )

    slots = get_free_slots(MONDAY, 1, now=NOW)

    assert starts(slots) == ["08:00", "09:30", "11:00"]


def test_tight_slot(db):
    # 11:00-12:00 would end after 11:30, so only 08:00 and 09:30 fit.
    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(8),
        end=time(11, 30),
    )

    slots = get_free_slots(MONDAY, 1, now=NOW)

    assert starts(slots) == ["08:00", "09:30"]


def test_blocked_day(db):
    BlockedDay.objects.create(date=MONDAY, reason="Holidays")

    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(8),
        end=time(11, 30),
    )

    slots = get_free_slots(MONDAY, 1, now=NOW)

    assert starts(slots) == []


def test_busy_date(db):
    Inquiry.objects.create(
        name="John John",
        phone="+48 600 000 000",
        category=Inquiry.Category.KITCHEN,
        slot_start=datetime.combine(
            MONDAY, time(9, 30), tzinfo=ZoneInfo("Europe/Warsaw")
        ),
    )

    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(8),
        end=time(12),
    )

    slots = get_free_slots(MONDAY, 1, now=NOW)

    assert starts(slots) == ["08:00", "11:00"]


def test_closed_inquiry(db):
    Inquiry.objects.create(
        name="John John",
        phone="+48 600 000 000",
        category=Inquiry.Category.KITCHEN,
        slot_start=datetime.combine(
            MONDAY, time(9, 30), tzinfo=ZoneInfo("Europe/Warsaw")
        ),
        status=Inquiry.Status.CLOSED,
    )

    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(8),
        end=time(12),
    )

    slots = get_free_slots(MONDAY, 1, now=NOW)

    assert starts(slots) == ["08:00", "09:30", "11:00"]


def test_past_terms(db):
    # Same-day booking allowed, so only the past 08:00 slot drops out.
    settings = ScheduleSettings.get_solo()
    settings.min_days_ahead = 0
    settings.save()
    now = datetime(2026, 11, 30, 8, 0, tzinfo=ZoneInfo("Europe/Warsaw"))  # Monday

    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(8),
        end=time(12),
    )

    slots = get_free_slots(MONDAY, 1, now=now)

    assert starts(slots) == ["09:30", "11:00"]


def test_no_slots_today_by_default(db):
    # Default min_days_ahead = 1: earliest booking is tomorrow.
    now = datetime(2026, 11, 30, 8, 0, tzinfo=ZoneInfo("Europe/Warsaw"))  # Monday

    WorkingHours.objects.create(
        weekday=WorkingHours.DaysWeek.MONDAY,
        start=time(8),
        end=time(12),
    )

    slots = get_free_slots(MONDAY, 1, now=now)

    assert starts(slots) == []
