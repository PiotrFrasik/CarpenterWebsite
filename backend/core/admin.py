from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from solo.admin import SingletonModelAdmin

from .models import Service, SiteConfig


@admin.register(SiteConfig)
class SiteConfigAdmin(SingletonModelAdmin):
    readonly_fields = ["calendar_link"]
    exclude = ["calendar_token"]

    # Token is hidden: editing it would break subscribed calendars.
    @admin.display(description="Link do kalendarza")
    def calendar_link(self, obj):
        url = reverse("calendar_feed", args=[obj.calendar_token])
        return format_html('<a href="{}">{}</a>', url, url)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ["name", "price_from", "order", "is_active"]
    list_editable = ["order", "is_active"]
