from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html
from solo.admin import SingletonModelAdmin

from .models import Service, SiteConfig


@admin.register(SiteConfig)
class SiteConfigAdmin(SingletonModelAdmin):
    readonly_fields = ["calendar_link"]
    exclude = ["calendar_token"]
    fieldsets = [
        (
            "Dane firmy",
            {
                "fields": ("company_name", "nip", "address", "opening_hours"),
            },
        ),
        (
            "Kontakt",
            {
                "fields": ("phone", "email", "whatsapp_number", "whatsapp_message"),
            },
        ),
        (
            "Linki",
            {
                "fields": ("facebook_url", "instagram_url", "google_maps_url"),
            },
        ),
        (
            "Nagłówek strony",
            {
                "fields": ("hero_image", "projects_count", "warranty_years"),
            },
        ),
        (
            "O mnie",
            {
                "fields": (
                    "about_title",
                    "about_text",
                    "materials_text",
                    "owner_photo",
                ),
            },
        ),
        (
            "Wygląd",
            {
                "fields": ("theme", "demo_mode"),
            },
        ),
        (
            "Zaawansowane",
            {"fields": ("google_place_id", "calendar_link"), "classes": ["collapse"]},
        ),
    ]

    # Token is hidden: editing it would break subscribed calendars.
    @admin.display(description="Link do kalendarza")
    def calendar_link(self, obj):
        url = reverse("calendar_feed", args=[obj.calendar_token])
        return format_html('<a href="{}">{}</a>', url, url)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ["name", "price_from", "order", "is_active"]
    list_editable = ["order", "is_active"]
