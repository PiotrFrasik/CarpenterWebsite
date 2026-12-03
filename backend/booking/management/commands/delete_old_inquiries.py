from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from booking.models import Inquiry
from config import settings


class Command(BaseCommand):
    help = "Delete inquiries older than 365 INQUIRY_RETENTION_DAYS (GDPR)."

    def handle(self, *args, **options):
        now = timezone.now()
        cutoff = now - timedelta(days=settings.INQUIRY_RETENTION_DAYS)
        count, _ = Inquiry.objects.filter(created_at__lt=cutoff).delete()

        self.stdout.write(f"Deleted inquiries: {count}")
