"""Add the six job listings from the supplied advertisements as PENDING review.

Pending listings are not visible to visitors. Staff check each employer, enter the MEA registration
number in Site settings (required for jobs outside India), then approve the listing in the admin panel.
Safe to run again: a listing that already exists is left exactly as it is.
"""
from django.core.management.base import BaseCommand

from careers.listing_data import LISTINGS, description_for
from careers.models import JobListing


class Command(BaseCommand):
    help = "Add the six advertised job listings as pending review (never published by this command)."

    def handle(self, *args, **options):
        created = 0
        for data in LISTINGS:
            _, is_new = JobListing.objects.get_or_create(
                title=data["title"], country=data["country"],
                defaults={
                    "employer_name": data["employer_name"],
                    "industry": data["industry"],
                    "city": data["city"],
                    "job_type": data["job_type"],
                    "work_mode": data["work_mode"],
                    "experience_level": data["experience_level"],
                    "experience_requirement": data["experience_requirement"],
                    "salary_min": data.get("salary_min"),
                    "salary_max": data.get("salary_max"),
                    "salary_currency": data.get("salary_currency", "INR"),
                    "salary_period": data.get("salary_period", "year"),
                    "description": description_for(data),
                    "requirements": "\n".join(data["requirements"]),
                    "how_to_apply": data["how_to_apply"],
                    "status": JobListing.Status.PENDING,
                },
            )
            created += is_new
        self.stdout.write(f"{created} new listing(s) added as pending review. {len(LISTINGS) - created} already there.")
