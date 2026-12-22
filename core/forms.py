"""Shared form behaviour: spam traps, consent capture and rate limiting."""
import time
from functools import wraps

from django import forms
from django.conf import settings
from django.core import signing
from django.core.cache import cache
from django.shortcuts import render
from django.utils import timezone

CONSENT_VERSION = "2026-12"
_SALT = "gcb.form-timestamp"


def name_empty_options(form):
    for field in form.fields.values():
        choices = list(getattr(field, "choices", []))
        if choices and choices[0][0] == "" and str(choices[0][1]).startswith("---"):
            field.choices = [("", "Choose one")] + choices[1:]


class SpamProtected(forms.Form):
    """Honeypot field plus a signed timestamp. Bots tend to fill every field and submit instantly."""

    website_url = forms.CharField(required=False, label="Leave this field empty")
    form_ts = forms.CharField(required=False, widget=forms.HiddenInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["form_ts"].initial = signing.dumps(int(time.time()), salt=_SALT)
        name_empty_options(self)

    def clean(self):
        cleaned = super().clean()
        generic = "This form could not be sent. Reload the page and try again."
        if cleaned.get("website_url"):
            raise forms.ValidationError(generic)
        try:
            started = signing.loads(cleaned.get("form_ts") or "", salt=_SALT, max_age=60 * 60 * 6)
        except signing.BadSignature:
            raise forms.ValidationError("This form expired. Reload the page and try again.")
        if time.time() - started < settings.FORM_MIN_SECONDS:
            raise forms.ValidationError("That was very fast. Please check your details and send again.")
        return cleaned


class ConsentFields(forms.Form):
    consent = forms.BooleanField(
        label="I agree that Global Career Bureau may use these details to respond to me, as described in the "
        "Privacy Policy.",
        error_messages={"required": "Tick this box so we are allowed to use your details to reply."},
    )
    marketing_opt_in = forms.BooleanField(
        required=False, label="Also email me career and education updates (optional)."
    )

    def stamp_consent(self, obj):
        obj.consent_at = timezone.now()
        obj.consent_version = CONSENT_VERSION
        if hasattr(obj, "marketing_opt_in"):
            obj.marketing_opt_in = self.cleaned_data.get("marketing_opt_in", False)


def client_ip(request):
    if settings.TRUST_X_FORWARDED_FOR:
        forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


def too_many(key, limit, window):
    """Count one attempt against key and report whether the limit is now exceeded."""
    cache_key = f"rl:{key}"
    if cache.add(cache_key, 1, window):
        return False
    try:
        return cache.incr(cache_key) > limit
    except ValueError:
        cache.add(cache_key, 1, window)
        return False


def limit_reached(key, limit):
    """Look at a counter without adding to it."""
    return cache.get(f"rl:{key}", 0) >= limit


def rate_limit(name, limit=10, window=3600):
    """Limit POST requests per visitor."""

    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if request.method == "POST" and too_many(f"{name}:{client_ip(request)}", limit, window):
                return render(request, "429.html", status=429)
            return view(request, *args, **kwargs)

        return wrapped

    return decorator
