from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from accounts.models import EmployerProfile, User, private_storage, resume_path
from core.models import SiteSettings

INDUSTRIES = [
    ("it", "Information Technology"), ("finance", "Finance and Banking"), ("engineering", "Engineering"),
    ("healthcare", "Healthcare"), ("management", "Management"), ("marketing", "Marketing"),
    ("sales", "Sales"), ("hospitality", "Hospitality"), ("education", "Education"),
    ("administration", "Administration"), ("design", "Design and Creative"), ("operations", "Operations"),
]
JOB_TYPES = [
    ("full_time", "Full-time"), ("part_time", "Part-time"), ("contract", "Contract"),
    ("internship", "Internship"), ("temporary", "Temporary"),
]
WORK_MODES = [("onsite", "On-site"), ("hybrid", "Hybrid"), ("remote", "Remote")]
EXPERIENCE_LEVELS = [
    ("entry", "Entry level (0-2 years)"), ("mid", "Mid level (3-5 years)"),
    ("senior", "Senior (6-10 years)"), ("lead", "Lead and executive (10+ years)"),
]
CURRENCIES = [(c, c) for c in ["INR", "USD", "GBP", "EUR", "CAD", "AUD", "AED", "SGD"]]


def is_india(country):
    return country.strip().lower() in {"india", "in", "bharat"}


class JobQuerySet(models.QuerySet):
    def public(self):
        """Listings a visitor may see: published, not past closing date, and from a verified or no account."""
        today = timezone.localdate()
        return (
            self.filter(status=JobListing.Status.PUBLISHED)
            .filter(Q(closing_date__isnull=True) | Q(closing_date__gte=today))
            .filter(Q(employer__isnull=True) | Q(employer__status=EmployerProfile.Status.APPROVED))
        )


class JobListing(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        PENDING = "pending", "Pending review"
        PUBLISHED = "published", "Published"
        CLOSED = "closed", "Closed"

    title = models.CharField("position title", max_length=160)
    employer_name = models.CharField("employer", max_length=200)
    employer = models.ForeignKey(EmployerProfile, null=True, blank=True, on_delete=models.CASCADE,
                                 related_name="jobs", verbose_name="employer account")
    industry = models.CharField(max_length=30, choices=INDUSTRIES)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default="India")
    job_type = models.CharField("employment type", max_length=20, choices=JOB_TYPES, default="full_time")
    work_mode = models.CharField(max_length=10, choices=WORK_MODES, default="onsite")
    experience_level = models.CharField(max_length=10, choices=EXPERIENCE_LEVELS, default="entry")
    experience_requirement = models.CharField(max_length=200)
    salary_min = models.PositiveIntegerField(null=True, blank=True)
    salary_max = models.PositiveIntegerField(null=True, blank=True)
    salary_currency = models.CharField(max_length=3, choices=CURRENCIES, default="INR")
    salary_period = models.CharField(max_length=5, choices=[("year", "per year"), ("month", "per month")],
                                     default="year")
    description = models.TextField()
    requirements = models.TextField(help_text="One requirement per line.")
    how_to_apply = models.TextField(
        "application instructions",
        default="Apply through this page with your resume. Never pay anyone in exchange for a job offer.",
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    is_demo = models.BooleanField("demonstration data", default=False,
                                  help_text="Clearly labels the listing as not a real vacancy.")
    closing_date = models.DateField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = JobQuerySet.as_manager()

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def __str__(self):
        return f"{self.title} - {self.employer_name}"

    def clean(self):
        errors = {}
        if self.salary_min and self.salary_max and self.salary_min > self.salary_max:
            errors["salary_max"] = "Maximum salary is lower than the minimum."
        if (self.status == self.Status.PUBLISHED and not self.is_demo and self.country
                and not is_india(self.country) and not SiteSettings.load().mea_rc_number):
            errors["status"] = (
                "Jobs outside India cannot be published until the MEA Recruiting Agent registration number "
                "is entered in Site settings (Emigration Act, 1983)."
            )
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        if self.status == self.Status.PUBLISHED and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("careers:detail", args=[slugify(f"{self.title} {self.city}") or "job", self.pk])

    @property
    def salary_display(self):
        if not (self.salary_min or self.salary_max):
            return "Not disclosed"
        if self.salary_min and self.salary_max:
            amount = f"{self.salary_min:,} to {self.salary_max:,}"
        elif self.salary_min:
            amount = f"From {self.salary_min:,}"
        else:
            amount = f"Up to {self.salary_max:,}"
        return f"{self.salary_currency} {amount} {self.get_salary_period_display()}"

    @property
    def requirement_list(self):
        return [line.strip("-• ").strip() for line in self.requirements.splitlines() if line.strip()]

    @property
    def valid_through(self):
        return self.closing_date or (self.published_at or timezone.now()).date() + timedelta(days=60)


class Application(models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        REVIEW = "review", "Under review"
        SHORTLISTED = "shortlisted", "Shortlisted"
        INTERVIEW = "interview", "Interview"
        OFFER = "offer", "Offer"
        UNSUCCESSFUL = "unsuccessful", "Not selected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    job = models.ForeignKey(JobListing, on_delete=models.CASCADE, related_name="applications")
    candidate = models.ForeignKey(User, on_delete=models.CASCADE, related_name="applications")
    resume = models.FileField(upload_to=resume_path, storage=private_storage)
    resume_name = models.CharField(max_length=200)
    cover_note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RECEIVED)
    staff_notes = models.TextField(blank=True, help_text="Visible to GCB staff only.")
    consent_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["job", "candidate"], name="one_application_per_job")]

    def __str__(self):
        return f"{self.candidate.full_name} for {self.job.title}"


@receiver(post_delete, sender=Application)
def remove_application_resume(sender, instance, **kwargs):
    if instance.resume:
        instance.resume.delete(save=False)
