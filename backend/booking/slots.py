from collections import defaultdict
from datetime import datetime, timedelta

from django.utils import timezone

from .models import BlockedDay, Inquiry, ScheduleSettings, WorkingHours


def get_free_slots(start_date, days, now=None) -> list:
    now = now or timezone.now()
    settings = ScheduleSettings.get_solo()

    days_ahead = timedelta(days=days)
    today = timezone.localdate(now)
    first_day = max(start_date, today + timedelta(days=settings.min_days_ahead))
    last_day = min(start_date + days_ahead, today + timedelta(days=settings.days_ahead))

    hours_by_weekday = defaultdict(list)
    for h in WorkingHours.objects.all():
        hours_by_weekday[h.weekday].append(h)

    blocked_days = set(
        BlockedDay.objects.filter(date__range=(first_day, last_day)).values_list(
            "date", flat=True
        )
    )

    taken_starts = set(
        Inquiry.objects.filter(slot_start__date__range=(first_day, last_day))
        .exclude(status=Inquiry.Status.CLOSED)
        .values_list("slot_start", flat=True)
    )

    slot = timedelta(minutes=settings.slot_minutes)
    step = slot + timedelta(minutes=settings.buffer_minutes)
    tz = timezone.get_current_timezone()
    slots = []

    day = first_day
    while day < last_day:
        if day not in blocked_days:
            for hours in hours_by_weekday[day.weekday()]:
                start = datetime.combine(day, hours.start, tzinfo=tz)
                end = datetime.combine(day, hours.end, tzinfo=tz)

                while start + slot <= end:
                    if start > now and start not in taken_starts:
                        slots.append((start, start + slot))

                    start += step

        day += timedelta(days=1)

    return slots
