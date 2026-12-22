from django.db import transaction

from accounts.models import User
from careers.models import JobListing

from .models import (Appointment, ContactEnquiry, EducationEnquiry, EmployerEnquiry, PartnerEnquiry,
                     ServiceRequest)

ENQUIRY_MODELS = [ContactEnquiry, EmployerEnquiry, EducationEnquiry, ServiceRequest, PartnerEnquiry, Appointment]


@transaction.atomic
def erase_person(email):
    """Delete a person's enquiries, bookings, account, applications and resume files. Staff accounts are kept."""
    email = email.strip().lower()
    user = User.objects.filter(email__iexact=email).first()
    if user and (user.is_staff or user.is_superuser):
        raise ValueError("Staff accounts cannot be erased from a data request.")
    for model in ENQUIRY_MODELS:
        model.objects.filter(email__iexact=email).delete()
    if user:
        Appointment.objects.filter(user=user).delete()
        # Keep candidates' application history: close and detach an employer's vacancies first.
        JobListing.objects.filter(employer__user=user).update(employer=None, status=JobListing.Status.CLOSED)
        user.delete()  # cascades to profiles, applications and their files
