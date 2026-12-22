"""Sample job listings for development. Every one is flagged and labelled as demonstration data."""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from careers.models import INDUSTRIES, JobListing

DEMO_EMPLOYER = "Demonstration Employer (not a real company)"

# industry, title, city, type, mode, level, salary (INR a year, or None)
SAMPLES = [
    ("it", "Software Developer", "Bengaluru", "full_time", "hybrid", "entry", (400000, 600000)),
    ("finance", "Financial Analyst", "Mumbai", "full_time", "onsite", "mid", (900000, 1300000)),
    ("engineering", "Mechanical Design Engineer", "Pune", "full_time", "onsite", "mid", (700000, 1000000)),
    ("healthcare", "Staff Nurse", "Chennai", "full_time", "onsite", "entry", None),
    ("management", "Project Manager", "Hyderabad", "full_time", "hybrid", "senior", (1800000, 2400000)),
    ("marketing", "Digital Marketing Executive", "Bengaluru", "full_time", "remote", "entry", (350000, 500000)),
    ("sales", "Business Development Manager", "Delhi", "full_time", "hybrid", "mid", None),
    ("hospitality", "Guest Relations Associate", "Goa", "temporary", "onsite", "entry", (300000, 380000)),
    ("education", "Academic Coordinator", "Mysuru", "full_time", "onsite", "mid", (500000, 700000)),
    ("administration", "Office Administrator", "Kochi", "part_time", "onsite", "entry", None),
    ("design", "Product Design Intern", "Bengaluru", "internship", "remote", "entry", (180000, 240000)),
    ("operations", "Operations Lead", "Ahmedabad", "contract", "onsite", "lead", (2000000, 2800000)),
]
YEARS = {"entry": "0 to 2 years", "mid": "3 to 5 years", "senior": "6 to 10 years", "lead": "Over 10 years"}


class Command(BaseCommand):
    help = "Add clearly labelled demonstration job listings."

    def add_arguments(self, parser):
        parser.add_argument("--force", action="store_true", help="Allow on a live (non-debug) site.")
        parser.add_argument("--remove", action="store_true", help="Delete all demonstration listings.")

    def handle(self, *args, force=False, remove=False, **options):
        if remove:
            count, _ = JobListing.objects.filter(is_demo=True).delete()
            self.stdout.write(f"Removed demonstration data ({count} records).")
            return
        if not settings.DEBUG and not force:
            raise CommandError("Refusing to add demonstration jobs to a live site. Use --force to override.")
        labels = dict(INDUSTRIES)
        for industry, title, city, job_type, mode, level, salary in SAMPLES:
            JobListing.objects.get_or_create(title=title, is_demo=True, defaults={
                "employer_name": DEMO_EMPLOYER, "industry": industry, "city": city, "job_type": job_type,
                "work_mode": mode, "experience_level": level, "experience_requirement": YEARS[level],
                "salary_min": salary[0] if salary else None, "salary_max": salary[1] if salary else None,
                "status": "published",
                "description": f"This is sample text used to demonstrate how a {title} vacancy in "
                               f"{labels[industry]} appears on this website. It is not a real job.",
                "requirements": "A sample qualification relevant to the role\nClear written and spoken "
                                "communication\nThe experience level shown above",
                "how_to_apply": "Demonstration only. No employer will review an application to this listing.",
            })
        self.stdout.write(f"{len(SAMPLES)} demonstration listings present.")
