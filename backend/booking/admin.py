from django.contrib import admin
from solo.admin import SingletonModelAdmin

from .models import BlockedDay, Inquiry, ScheduleSettings, WorkingHours


@admin.register(WorkingHours)
class WorkingHoursAdmin(admin.ModelAdmin):
    list_display = ["weekday", "start", "end"]


@admin.register(ScheduleSettings)
class ScheduleSettingsAdmin(SingletonModelAdmin):
    pass


@admin.register(BlockedDay)
class BlockedDayAdmin(admin.ModelAdmin):
    list_display = ["date", "reason"]


@admin.register(Inquiry)
class InquiryAdmin(admin.ModelAdmin):
    list_display = ["created_at", "name", "phone", "category", "slot_start", "status"]
    list_editable = ["status"]
    list_filter = ["status", "category", "created_at"]
    search_fields = ["name", "phone", "email", "town"]

    # Dane od klienta są tylko do odczytu w istniejących zgłoszeniach.
    # Przy dodawaniu (obj=None) wszystko jest edytowalne, żeby stolarz mógł
    # wpisać zgłoszenie z telefonu i zająć nim termin na stronie.
    def get_readonly_fields(self, request, obj=None):
        if obj is None:
            return []
        return [
            "name",
            "phone",
            "email",
            "town",
            "category",
            "description",
            "gdpr_consent",
            "created_at",
        ]
