from datetime import time, timedelta

from django import forms
from django.utils import timezone

from content.models import Destination
from core.forms import ConsentFields, SpamProtected

from .models import (Appointment, ContactEnquiry, DataRequest, EducationEnquiry, EmployerEnquiry,
                     PartnerEnquiry, ServiceRequest)

TIME_SLOTS = [(f"{h:02d}:00", f"{h:02d}:00 IST") for h in range(9, 19)]


class EnquiryForm(ConsentFields, SpamProtected, forms.ModelForm):
    base_order = ["name", "email", "phone"]
    tail_order = ["message", "consent", "marketing_opt_in", "website_url", "form_ts"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field, token in [("name", "name"), ("email", "email"), ("phone", "tel")]:
            self.fields[field].widget.attrs["autocomplete"] = token
        self.fields["message"].widget = forms.Textarea(attrs={"rows": 5})
        self.fields["message"].max_length = 4000
        middle = [f for f in self.fields if f not in self.base_order + self.tail_order]
        self.order_fields(self.base_order + middle + self.tail_order)

    def save(self, commit=True):
        obj = super().save(commit=False)
        self.stamp_consent(obj)
        if commit:
            obj.save()
        return obj


class ContactForm(EnquiryForm):
    class Meta:
        model = ContactEnquiry
        fields = ["name", "email", "phone", "subject", "message"]


class EmployerEnquiryForm(EnquiryForm):
    class Meta:
        model = EmployerEnquiry
        fields = ["name", "email", "phone", "company", "hiring_type", "roles", "openings", "location", "message"]
        labels = {"message": "Tell us about your requirement"}


class EducationEnquiryForm(EnquiryForm):
    destination = forms.ChoiceField(required=False, label="Preferred destination")

    class Meta:
        model = EducationEnquiry
        fields = ["name", "email", "phone", "destination", "study_level", "course_interest", "intake",
                  "is_guardian", "message"]
        labels = {"is_guardian": "I am a parent or guardian asking for a student", "message": "Your question"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        names = Destination.objects.filter(is_published=True).values_list("name", flat=True)
        self.fields["destination"].choices = [("", "Not decided yet")] + [(n, n) for n in names]


class ServiceRequestForm(EnquiryForm):
    class Meta:
        model = ServiceRequest
        fields = ["name", "email", "phone", "message"]
        labels = {"message": "What do you need help with?"}


class PartnerForm(EnquiryForm):
    class Meta:
        model = PartnerEnquiry
        fields = ["name", "email", "phone", "organisation", "organisation_type", "website", "country", "message"]
        labels = {"message": "How would you like to work together?"}


class AppointmentForm(EnquiryForm):
    preferred_time = forms.ChoiceField(choices=[("", "Choose a time")] + TIME_SLOTS)
    attendee = forms.ChoiceField(label="Who is the session for?", choices=[
        ("", "Choose one"),
        ("self", "Me, and I am 18 or older"),
        ("minor", "A student under 18; I am the parent or guardian"),
    ])

    class Meta:
        model = Appointment
        fields = ["name", "email", "phone", "service", "preferred_date", "preferred_time", "message"]
        labels = {"message": "Brief description of your requirements"}
        widgets = {"preferred_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["phone"].required = True
        today = timezone.localdate()
        self.fields["preferred_date"].widget.attrs.update(
            min=(today + timedelta(days=1)).isoformat(), max=(today + timedelta(days=90)).isoformat()
        )

    def clean_preferred_date(self):
        value = self.cleaned_data["preferred_date"]
        today = timezone.localdate()
        if not today < value <= today + timedelta(days=90):
            raise forms.ValidationError("Choose a date from tomorrow up to 90 days ahead.")
        return value

    def clean_preferred_time(self):
        hour, minute = self.cleaned_data["preferred_time"].split(":")
        return time(int(hour), int(minute))

    def save(self, commit=True):
        obj = super().save(commit=False)
        obj.for_minor = self.cleaned_data["attendee"] == "minor"
        if commit:
            obj.save()
        return obj


class DataRequestForm(SpamProtected, forms.ModelForm):
    class Meta:
        model = DataRequest
        fields = ["request_type", "name", "email", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 4})}
