from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone

from core.forms import CONSENT_VERSION, SpamProtected

from .models import CandidateProfile, EmployerProfile, User
from .validators import validate_resume


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))

    def __init__(self, request=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request
        self.user = None

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("email") and cleaned.get("password"):
            self.user = authenticate(self.request, username=cleaned["email"].lower(), password=cleaned["password"])
            if self.user is None:
                raise forms.ValidationError("That email and password do not match an active account.")
        return cleaned


class RegistrationForm(SpamProtected):
    full_name = forms.CharField(max_length=150, widget=forms.TextInput(attrs={"autocomplete": "name"}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    password1 = forms.CharField(
        label="Password", help_text="At least 10 characters, and not a common password.",
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    password2 = forms.CharField(
        label="Repeat password", widget=forms.PasswordInput(attrs={"autocomplete": "new-password"})
    )
    adult = forms.BooleanField(
        label="I am 18 or older.",
        error_messages={"required": "Accounts are for adults. A parent or guardian can book for a student."},
    )
    consent = forms.BooleanField(
        label="I accept the Terms and Conditions and have read the Privacy Policy.",
        error_messages={"required": "Accept the terms to create an account."},
    )

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account already uses this email. Sign in instead.")
        return email

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("password1"), cleaned.get("password2")
        if p1 and p2 and p1 != p2:
            self.add_error("password2", "The two passwords are different.")
        elif p1:
            candidate = User(email=cleaned.get("email", ""), full_name=cleaned.get("full_name", ""))
            try:
                validate_password(p1, candidate)
            except forms.ValidationError as error:
                self.add_error("password1", error)
        return cleaned

    def create_user(self, role):
        return User.objects.create_user(
            self.cleaned_data["email"], self.cleaned_data["password1"],
            full_name=self.cleaned_data["full_name"], role=role,
            consent_at=timezone.now(), consent_version=CONSENT_VERSION,
        )


class EmployerRegistrationForm(RegistrationForm):
    company_name = forms.CharField(max_length=200, widget=forms.TextInput(attrs={"autocomplete": "organization"}))
    website = forms.URLField(required=False, assume_scheme="https")
    location = forms.CharField(max_length=160, label="Company location")
    contact_phone = forms.CharField(max_length=30, widget=forms.TextInput(attrs={"autocomplete": "tel"}))

    field_order = ["full_name", "email", "company_name", "website", "location", "contact_phone",
                   "password1", "password2", "adult", "consent"]


class ResumeField(forms.FileField):
    def __init__(self, **kwargs):
        kwargs.setdefault("help_text", "PDF or Word (.docx), up to 5 MB.")
        kwargs.setdefault("widget", forms.FileInput(attrs={"accept": ".pdf,.docx"}))
        super().__init__(**kwargs)
        self.validators.append(validate_resume)


class CandidateProfileForm(forms.ModelForm):
    full_name = forms.CharField(max_length=150)
    new_resume = ResumeField(required=False, label="Upload a new resume")

    class Meta:
        model = CandidateProfile
        fields = ["phone", "location", "headline", "experience_years", "skills", "education"]
        labels = {"experience_years": "Years of work experience", "headline": "Professional headline"}
        widgets = {"skills": forms.Textarea(attrs={"rows": 3}), "education": forms.Textarea(attrs={"rows": 3})}

    field_order = ["full_name", "headline", "phone", "location", "experience_years", "skills", "education",
                   "new_resume"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["full_name"].initial = self.instance.user.full_name
        self.order_fields(self.field_order)

    def save(self, commit=True):
        profile = super().save(commit=False)
        upload = self.cleaned_data.get("new_resume")
        if upload:
            if profile.resume:
                profile.resume.delete(save=False)
            profile.resume_name = upload.name[:200]
            profile.resume.save(upload.name, upload, save=False)
        profile.user.full_name = self.cleaned_data["full_name"]
        profile.user.save(update_fields=["full_name"])
        profile.save()
        return profile


class EmployerProfileForm(forms.ModelForm):
    class Meta:
        model = EmployerProfile
        fields = ["company_name", "website", "industry", "location", "contact_phone", "about"]
        widgets = {"about": forms.Textarea(attrs={"rows": 4})}
