from datetime import datetime, time
from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse
from django.utils import timezone

from booking.models import WorkingHours

NOW = datetime(2026, 11, 27, 12, 0, tzinfo=ZoneInfo("Europe/Warsaw"))  # Friday


@pytest.fixture(autouse=True)
def fixed_now(monkeypatch):
    monkeypatch.setattr(timezone, "now", lambda: NOW)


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
