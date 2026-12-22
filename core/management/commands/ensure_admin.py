"""Create the first administrator from environment variables, for hosts without a terminal."""
import os

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError

from accounts.models import User


class Command(BaseCommand):
    help = "Create an administrator from ADMIN_EMAIL and ADMIN_PASSWORD, if none exists."

    def handle(self, *args, **options):
        email = os.environ.get("ADMIN_EMAIL", "").strip().lower()
        password = os.environ.get("ADMIN_PASSWORD", "")
        if not email or not password:
            self.stdout.write("ADMIN_EMAIL or ADMIN_PASSWORD not set. No administrator created.")
            return
        if User.objects.filter(is_superuser=True).exists():
            self.stdout.write("An administrator already exists. Nothing changed.")
            return
        if User.objects.filter(email=email).exists():
            raise CommandError("ADMIN_EMAIL belongs to an existing account. Use a different address.")
        try:
            validate_password(password, User(email=email, full_name="Administrator"))
        except ValidationError as error:
            raise CommandError("ADMIN_PASSWORD is too weak: " + " ".join(error.messages))
        User.objects.create_superuser(email, password, full_name="Administrator")
        self.stdout.write("Administrator created.")
