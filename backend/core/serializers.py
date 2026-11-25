from rest_framework import serializers

from .models import Service, SiteConfig


class SiteConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteConfig
        fields = [
            "company_name",
            "phone",
            "address",
            "opening_hours",
            "about_title",
            "nip",
            "whatsapp_number",
            "whatsapp_message",
            "about_text",
            "materials_text",
            "email",
            "facebook_url",
            "instagram_url",
            "google_maps_url",
            "theme",
            "demo_mode",
        ]


class ServicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ["name", "description", "price_from"]
