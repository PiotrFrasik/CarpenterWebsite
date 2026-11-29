from datetime import timedelta
from email.utils import parseaddr
from datetime import UTC

from django.conf import settings
from django.utils import timezone
from icalendar import Calendar, Event


def uid_domain():
    return parseaddr(settings.DEFAULT_FROM_EMAIL)[1].rpartition("@")[2] or "localhost"


# Caller passes only inquiries with a slot.
def inquiry_event(inquiry, slot_minutes, summary):
    event = Event()
    # e.g. "inquiry-1@domain.com"
    event.add("uid", f"inquiry-{inquiry.pk}@{uid_domain()}")
    event.add("summary", summary)
    event.add("dtstamp", timezone.now())

    if inquiry.town:
        event.add("location", inquiry.town)
    
    # Convert to UTC: a universal format that every calendar app understands.
    start = inquiry.slot_start.astimezone(UTC)
    event.add("dtstart", start)
    event.add("dtend", start + timedelta(minutes=slot_minutes))

    return event


def calendar_bytes(events):
    cal = Calendar()
    cal.add("prodid", "-//Carpenter site//PL")
    cal.add("version", "2.0")

    for event in events:
        cal.add_component(event)

    return cal.to_ical()
