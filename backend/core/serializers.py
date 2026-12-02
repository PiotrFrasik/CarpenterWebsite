from rest_framework import serializers

from .models import Service, SiteConfig


class SiteConfigSerializer(serializers.ModelSerializer):
    hero_image = serializers.SerializerMethodField()
    owner_photo = serializers.SerializerMethodField()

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
            "hero_image",
            "owner_photo",
            "projects_count",
            "warranty_years",
        ]

    def get_hero_image(self, obj):
        if obj.hero_image:
            return obj.hero_webp.url
        else:
            return None

    def get_owner_photo(self, obj):
        if obj.owner_photo:
            return obj.owner_photo_webp.url
        else:
            return None


class ServicesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ["name", "description", "price_from"]
