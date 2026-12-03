from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from django.core.cache import cache
from django.core.management import call_command
from django.utils import timezone

from booking.models import Inquiry
from config import settings

NOW = datetime(2026, 11, 27, 12, 0, tzinfo=ZoneInfo("Europe/Warsaw"))  # Friday


@pytest.fixture(autouse=True)
def fixed_now(monkeypatch):
    cache.clear()
    monkeypatch.setattr(timezone, "now", lambda: NOW)


def make_inquiry(created_at=NOW, status=Inquiry.Status.NEW):
    inquiry = Inquiry.objects.create(
        name="John Smith",
        phone="+48 600 000 000",
        email="carpenter@example.com",
        category=Inquiry.Category.KITCHEN,
        status=status,
    )

    Inquiry.objects.filter(pk=inquiry.pk).update(created_at=created_at)

    return inquiry


def test_delete_old_inquiries_removes_only_older_than_retention(db):
    recent = make_inquiry(created_at=NOW - timedelta(days=364))
    old = make_inquiry(created_at=NOW - timedelta(days=366))

    call_command("delete_old_inquiries")

    assert Inquiry.objects.filter(pk=recent.pk).exists()
    assert not Inquiry.objects.filter(pk=old.pk).exists()


def test_delete_old_inquiries_uses_retention_days_from_settings(db):
    settings.INQUIRY_RETENTION_DAYS = 30
    recent = make_inquiry(created_at=NOW - timedelta(days=29))
    old = make_inquiry(created_at=NOW - timedelta(days=31))

    call_command("delete_old_inquiries")

    assert Inquiry.objects.filter(pk=recent.pk).exists()
    assert not Inquiry.objects.filter(pk=old.pk).exists()
