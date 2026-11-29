import logging

from django.core.mail import EmailMessage
from django.template.loader import render_to_string

from core.models import SiteConfig

from .ical import calendar_bytes, inquiry_event
from .models import ScheduleSettings

logger = logging.getLogger(__name__)


def send_owner_email(inquiry, site_config, attachment):
    if not site_config.email:
        logger.warning(
            "Owner email skipped: no email in site settings, inquiry %s", inquiry.pk
        )
        return

    name = " ".join(inquiry.name.split())
    subject = f"Nowe zgłoszenie: {inquiry.get_category_display()} - {name}"
    body = render_to_string(
        "booking/emails/owner.txt",
        {"inquiry": inquiry, "has_attachment": attachment is not None},
    )

    message = EmailMessage(
        subject=subject,
        body=body,
        to=[site_config.email],
        reply_to=[inquiry.email] if inquiry.email else None,
    )
    if attachment is not None:
        message.attach(attachment.name, attachment.read(), attachment.content_type)
    message.send()


def send_client_email(inquiry, site_config):
    if not inquiry.email:
        return

    subject = f"Potwierdzenie zgłoszenia - {site_config.company_name}"
    body = render_to_string(
        "booking/emails/client.txt", {"inquiry": inquiry, "site_config": site_config}
    )

    message = EmailMessage(
        subject=subject,
        body=body,
        to=[inquiry.email],
        reply_to=[site_config.email] if site_config.email else None,
    )

    if inquiry.slot_start:
        slot_minutes = ScheduleSettings.get_solo().slot_minutes
        summary = f"Pomiar – {site_config.company_name}"
        event = inquiry_event(inquiry, slot_minutes, summary)
        message.attach("pomiar.ics", calendar_bytes([event]), "text/calendar")

    message.send()


def send_inquiry_emails(inquiry, attachment=None):
    site_config = SiteConfig.get_solo()

    try:
        send_owner_email(inquiry, site_config, attachment)
    except OSError:
        logger.exception("Owner email failed, inquiry %s", inquiry.pk)

    try:
        send_client_email(inquiry, site_config)
    except OSError:
        logger.exception("Client email failed, inquiry %s", inquiry.pk)
