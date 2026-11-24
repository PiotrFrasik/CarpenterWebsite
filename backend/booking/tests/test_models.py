from datetime import date, datetime, time
from zoneinfo import ZoneInfo

import pytest
from django.db import IntegrityError

from booking.models import BlockedDay, Inquiry, ScheduleSettings, WorkingHours

SLOT = datetime(2026, 12, 1, 10, 0, tzinfo=ZoneInfo("Europe/Warsaw"))


def make_inquiry(**fields):
    data = {
        "name": "John Smith",
        "phone": "+48 600 000 000",
        "category": Inquiry.Category.KITCHEN,
    }
    data.update(fields)
    return Inquiry.objects.create(**data)


@pytest.mark.django_db
def test_end_before_start():
    with pytest.raises(IntegrityError):
        WorkingHours.objects.create(weekday=0, start=time(16), end=time(8))


@pytest.mark.django_db
def test_default_settings_from_ScheduleSettings():
    defaults = ScheduleSettings.get_solo()
    assert defaults.slot_minutes == 60
    assert defaults.buffer_minutes == 30
    assert defaults.days_ahead == 14


@pytest.mark.django_db
def test_disabling_block_the_same_day():
    BlockedDay.objects.create(date=date(2026, 12, 28), reason="Day off")

    with pytest.raises(IntegrityError):
        BlockedDay.objects.create(date=date(2026, 12, 28), reason="Day off")


@pytest.mark.django_db
def test_new_inquiry_with_status_new():
    inquiry = make_inquiry()

    assert inquiry.status == Inquiry.Status.NEW


@pytest.mark.django_db
def test_two_active_inquiries_with_the_same_slot_are_rejected():
    make_inquiry(slot_start=SLOT)

    with pytest.raises(IntegrityError):
        make_inquiry(name="Anna Nowak", slot_start=SLOT)


@pytest.mark.django_db
def test_closed_inquiry_frees_the_slot():
    make_inquiry(slot_start=SLOT, status=Inquiry.Status.CLOSED)

    make_inquiry(name="Anna Nowak", slot_start=SLOT)

    assert Inquiry.objects.filter(slot_start=SLOT).count() == 2


@pytest.mark.django_db
def test_many_inquiries_without_slot_are_ok():
    make_inquiry(slot_start=None)
    make_inquiry(name="Anna Nowak", slot_start=None)

    assert Inquiry.objects.filter(slot_start__isnull=True).count() == 2
