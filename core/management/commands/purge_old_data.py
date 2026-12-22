"""Data retention. Run on a schedule (for example monthly). Shows what would go unless --apply is given."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from careers.models import Application
from enquiries.erasure import ENQUIRY_MODELS

ENQUIRY_MONTHS = 24
APPLICATION_MONTHS = 12


class Command(BaseCommand):
    help = "Delete closed enquiries and finished applications older than the retention period."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true", help="Actually delete.")

    def handle(self, *args, apply=False, **options):
        now = timezone.now()
        targets = []
        for model in ENQUIRY_MODELS:
            done = ["completed", "cancelled"] if model.__name__ == "Appointment" else ["closed"]
            targets.append((model.__name__, model.objects.filter(
                status__in=done, updated_at__lt=now - timedelta(days=30 * ENQUIRY_MONTHS))))
        targets.append(("Application", Application.objects.filter(
            status__in=["unsuccessful", "withdrawn"], updated_at__lt=now - timedelta(days=30 * APPLICATION_MONTHS))))

        for name, queryset in targets:
            count = queryset.count()
            if apply and count:
                for obj in queryset:  # one by one so resume files are removed too
                    obj.delete()
            self.stdout.write(f"{name}: {count} {'deleted' if apply else 'would be deleted'}")
