from datetime import date, timedelta

from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponse
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.views import View
from rest_framework import status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from core.models import SiteConfig

from .emails import send_inquiry_emails
from .ical import calendar_bytes, inquiry_event
from .models import Inquiry, ScheduleSettings
from .serializers import InquirySerializer, SlotTaken
from .slots import get_free_slots


class SlotsView(APIView):
    def get(self, request):
        start_date = request.query_params.get("from", timezone.localdate().isoformat())
        try:
            start_date = date.fromisoformat(start_date)
        except ValueError:
            return Response(
                {"from": ["Invalid date, use format YYYY-MM-DD."]}, status=400
            )

        days_ahead = ScheduleSettings.get_solo().days_ahead
        days = request.query_params.get("days", days_ahead)
        try:
            days = int(days)
        except ValueError:
            return Response({"days": ["Days must be a whole number."]}, status=400)

        if days < 1:
            return Response({"days": ["Days cannot be less than 1."]}, status=400)

        # Cap at the days left in the booking window: same result, no overflow.
        window_end = timezone.localdate() + timedelta(days=days_ahead)
        days = min(days, (window_end - start_date).days)

        slots = get_free_slots(start_date, days)

        return Response(
            [
                {"start": start.isoformat(), "end": end.isoformat()}
                for start, end in slots
            ]
        )


class InquiryCreateView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "inquiries"

    def post(self, request):
        serializer = InquirySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Honeypot: bots fill the hidden field. Pretend success, save nothing.
        if serializer.validated_data.get("website"):
            return Response({"id": 0}, status=status.HTTP_201_CREATED)

        serializer.validated_data.pop("website", None)
        attachment = serializer.validated_data.pop("attachment", None)

        try:
            with transaction.atomic():
                inquiry = serializer.save()
        except IntegrityError:
            # Two people booked the same slot at the same moment: the DB
            # constraint let only the first one in.
            raise SlotTaken from None

        send_inquiry_emails(inquiry, attachment)

        return Response({"id": inquiry.id}, status=status.HTTP_201_CREATED)


class CalendarFeedView(View):
    def get(self, request, token):

        site_config = SiteConfig.get_solo()

        # compare_tokens
        if not constant_time_compare(token, site_config.calendar_token):
            raise Http404

        since = timezone.now() - timedelta(days=30)

        inquiries = (
            Inquiry.objects.filter(slot_start__isnull=False, slot_start__gte=since)
            .exclude(status=Inquiry.Status.CLOSED)
            .order_by("slot_start")
        )

        slot_minutes = ScheduleSettings.get_solo().slot_minutes
        events = []

        for inquiry in inquiries:
            summary = f"Pomiar: {inquiry.name} - {inquiry.get_category_display()}"
            description = (
                f"Tel: {inquiry.phone}\n"
                f"E-mail: {inquiry.email or '-'}\n\n"
                f"{inquiry.description}"
            )
            events.append(inquiry_event(inquiry, slot_minutes, summary, description))

        calendar_name = f"Pomiary - {site_config.company_name}"

        return HttpResponse(
            calendar_bytes(events, calendar_name),
            content_type="text/calendar; charset=utf-8",
        )
