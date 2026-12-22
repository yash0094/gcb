from django import forms
from django.utils import timezone

from accounts.forms import ResumeField
from core.forms import name_empty_options

from .models import EXPERIENCE_LEVELS, INDUSTRIES, JOB_TYPES, WORK_MODES, JobListing


def with_any(label, choices):
    return [("", label)] + list(choices)


class JobSearchForm(forms.Form):
    q = forms.CharField(required=False, label="Job title or keyword", max_length=80)
    industry = forms.ChoiceField(required=False, choices=with_any("All industries", INDUSTRIES))
    location = forms.CharField(required=False, label="Location", max_length=80)
    job_type = forms.ChoiceField(required=False, label="Employment type", choices=with_any("Any type", JOB_TYPES))
    experience = forms.ChoiceField(required=False, label="Experience level",
                                   choices=with_any("Any experience", EXPERIENCE_LEVELS))
    mode = forms.ChoiceField(required=False, label="Workplace", choices=with_any("Any workplace", WORK_MODES))
    salary_min = forms.IntegerField(required=False, min_value=0, max_value=10**9, label="Salary from (INR a year)")
    salary_max = forms.IntegerField(required=False, min_value=0, max_value=10**9, label="Salary to (INR a year)")


class ApplicationForm(forms.Form):
    use_saved = forms.BooleanField(required=False, label="Use the resume saved in my profile")
    resume = ResumeField(required=False, label="Or upload a resume for this application")
    cover_note = forms.CharField(required=False, max_length=3000, widget=forms.Textarea(attrs={"rows": 6}),
                                 label="Cover note (optional)")
    consent = forms.BooleanField(
        label="I agree to Global Career Bureau sharing this application and resume with the employer.",
        error_messages={"required": "We need your permission before sharing your application."},
    )

    def __init__(self, *args, saved_resume=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.saved_resume = saved_resume
        if saved_resume:
            self.fields["use_saved"].help_text = f"Saved file: {saved_resume}"
            self.fields["use_saved"].initial = True
        else:
            del self.fields["use_saved"]
            self.fields["resume"].label = "Resume"

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get("resume") and not cleaned.get("use_saved") and "resume" not in self.errors:
            self.add_error("resume", "Attach a resume to apply.")
        return cleaned


class EmployerJobForm(forms.ModelForm):
    class Meta:
        model = JobListing
        fields = ["title", "industry", "city", "country", "job_type", "work_mode", "experience_level",
                  "experience_requirement", "salary_min", "salary_max", "salary_currency", "salary_period",
                  "description", "requirements", "how_to_apply", "closing_date"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 8}),
            "requirements": forms.Textarea(attrs={"rows": 6}),
            "how_to_apply": forms.Textarea(attrs={"rows": 3}),
            "closing_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        name_empty_options(self)

    def clean_closing_date(self):
        value = self.cleaned_data.get("closing_date")
        if value and value < timezone.localdate():
            raise forms.ValidationError("Choose a date from today onwards.")
        return value


class ApplicationStatusForm(forms.Form):
    status = forms.ChoiceField(label="Application status", choices=[
        ("review", "Under review"), ("shortlisted", "Shortlisted"), ("interview", "Interview"),
        ("offer", "Offer"), ("unsuccessful", "Not selected"),
    ])
