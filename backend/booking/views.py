from datetime import date, timedelta

from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ScheduleSettings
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
