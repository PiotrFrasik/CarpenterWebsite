from django.core.validators import FileExtensionValidator
from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import APIException

from .models import Inquiry
from .slots import get_free_slots

FILE_EXTENSIONS = ["jpg", "jpeg", "png", "pdf"]
MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB


def validate_file_size(file):
    if file.size > MAX_FILE_SIZE_BYTES:
        raise serializers.ValidationError("Plik może mieć najwyżej 15 MB.")
    return file


class SlotTaken(APIException):
    status_code = 409
    default_detail = {"slot_start": ["Termin jest już zajęty"]}


class InquirySerializer(serializers.ModelSerializer):
    attachment = serializers.FileField(
        required=False,
        write_only=True,
        validators=[
            FileExtensionValidator(allowed_extensions=FILE_EXTENSIONS),
            validate_file_size,
        ],
    )
    # Honeypot: hidden in the form, so only bots fill it in. Never saved.
    website = serializers.CharField(required=False, write_only=True, allow_blank=True)

    class Meta:
        model = Inquiry
        fields = [
            "name",
            "phone",
            "email",
            "town",
            "category",
            "description",
            "slot_start",
            "gdpr_consent",
            "attachment",
            "website",
        ]
        extra_kwargs = {"gdpr_consent": {"required": True}}

    def validate_gdpr_consent(self, value):
        if not value:
            raise serializers.ValidationError("Zgoda jest wymagana.")

        return value

    def validate_slot_start(self, value):
        if value is None:
            return value

        slot_start_is_taken = (
            Inquiry.objects.filter(slot_start=value)
            .exclude(status=Inquiry.Status.CLOSED)
            .exists()
        )

        if slot_start_is_taken:
            raise SlotTaken

        day = timezone.localdate(value)
        free_starts_slots = set(start for start, end in get_free_slots(day, 1))

        if value in free_starts_slots:
            return value

        raise serializers.ValidationError("Niedostępny termin.")
