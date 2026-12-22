import secrets

from django.db import models

from accounts.models import User

SERVICE_CHOICES = [
    ("counselling", "One-to-one career counselling"), ("student", "Student career guidance"),
    ("planning", "Professional career planning"), ("change", "Career change guidance"),
    ("interview", "Interview preparation"), ("resume", "Resume development"),
    ("higher_education", "Higher education guidance"),
]


def make_reference():
    return "GCB-" + secrets.token_hex(4).upper()


class Enquiry(models.Model):
    class Status(models.TextChoices):
        NEW = "new", "New"
        IN_PROGRESS = "in_progress", "In progress"
        CLOSED = "closed", "Closed"

    reference = models.CharField(max_length=16, default=make_reference, unique=True, editable=False)
    name = models.CharField("full name", max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    internal_notes = models.TextField(blank=True)
    consent_at = models.DateTimeField(null=True, blank=True)
    consent_version = models.CharField(max_length=20, blank=True)
    marketing_opt_in = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} - {self.name}"


class ContactEnquiry(Enquiry):
    subject = models.CharField(max_length=160)

    class Meta(Enquiry.Meta):
        verbose_name_plural = "contact enquiries"


class EmployerEnquiry(Enquiry):
    company = models.CharField(max_length=200)
    hiring_type = models.CharField(max_length=20, choices=[
        ("permanent", "Permanent recruitment"), ("contract", "Contract recruitment"),
        ("workforce", "Workforce solutions"), ("screening", "Candidate screening"),
        ("partnership", "Recruitment partnership"),
    ])
    roles = models.CharField("roles you are hiring for", max_length=300)
    openings = models.PositiveIntegerField("number of openings", null=True, blank=True)
    location = models.CharField(max_length=160)

    class Meta(Enquiry.Meta):
        verbose_name_plural = "employer enquiries"


class EducationEnquiry(Enquiry):
    destination = models.CharField("preferred destination", max_length=80, blank=True)
    study_level = models.CharField(max_length=20, choices=[
        ("school", "After Class 10 or 12"), ("undergraduate", "Undergraduate"), ("postgraduate", "Postgraduate"),
        ("doctoral", "Doctoral"), ("vocational", "Vocational or professional"),
    ])
    course_interest = models.CharField("course or subject of interest", max_length=160, blank=True)
    intake = models.CharField("intended intake", max_length=60, blank=True)
    is_guardian = models.BooleanField("sent by a parent or guardian", default=False)

    class Meta(Enquiry.Meta):
        verbose_name_plural = "education enquiries"


class ServiceRequest(Enquiry):
    service_name = models.CharField("service", max_length=120)


class PartnerEnquiry(Enquiry):
    organisation = models.CharField(max_length=200)
    organisation_type = models.CharField(max_length=20, choices=[
        ("university", "University"), ("college", "College or school"), ("training", "Training provider"),
        ("company", "Company"), ("other", "Other"),
    ])
    website = models.URLField(blank=True)
    country = models.CharField(max_length=80)

    class Meta(Enquiry.Meta):
        verbose_name_plural = "partner enquiries"


class Appointment(Enquiry):
    class Status(models.TextChoices):
        REQUESTED = "requested", "Requested"
        CONFIRMED = "confirmed", "Confirmed"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="appointments")
    service = models.CharField("service required", max_length=30, choices=SERVICE_CHOICES)
    preferred_date = models.DateField()
    preferred_time = models.TimeField()
    for_minor = models.BooleanField("booked by a parent or guardian for a student under 18", default=False)
    meeting_details = models.TextField(blank=True, help_text="Sent to the client when you confirm.")

    class Meta:
        ordering = ["-created_at"]


class DataRequest(models.Model):
    class Type(models.TextChoices):
        ACCESS = "access", "Send me a copy of my data"
        CORRECTION = "correction", "Correct my data"
        DELETION = "deletion", "Delete my data"
        WITHDRAW = "withdraw", "Withdraw my consent"
        GRIEVANCE = "grievance", "Raise a privacy complaint"

    class Status(models.TextChoices):
        NEW = "new", "New"
        IN_PROGRESS = "in_progress", "In progress"
        COMPLETED = "completed", "Completed"
        REJECTED = "rejected", "Rejected"

    reference = models.CharField(max_length=16, default=make_reference, unique=True, editable=False)
    request_type = models.CharField("what would you like us to do", max_length=20, choices=Type.choices)
    name = models.CharField("full name", max_length=150)
    email = models.EmailField()
    message = models.TextField("details", blank=True)
    identity_verified = models.BooleanField(
        default=False, help_text="Confirm the requester controls this email before erasing anything."
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.reference} - {self.get_request_type_display()}"
