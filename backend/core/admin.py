from django.contrib import admin
from solo.admin import SingletonModelAdmin

from .models import Service, SiteConfig


@admin.register(SiteConfig)
class SiteConfigAdmin(SingletonModelAdmin):
    # Generated automatically; a manual edit would break subscribed calendars.
    readonly_fields = ["calendar_token"]


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ["name", "price_from", "order", "is_active"]
    list_editable = ["order", "is_active"]
