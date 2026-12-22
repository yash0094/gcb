from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from careers.models import Application
from core.forms import client_ip, limit_reached, rate_limit, too_many
from core.notify import notify_staff
from enquiries.models import Appointment, DataRequest

from .forms import (CandidateProfileForm, EmployerProfileForm, EmployerRegistrationForm, LoginForm,
                    RegistrationForm)
from .models import CandidateProfile, EmployerProfile, User


def role_required(role):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(request, *args, **kwargs):
            if request.user.role != role:
                raise PermissionDenied
            return view(request, *args, **kwargs)

        return wrapped

    return decorator


candidate_required = role_required(User.Role.CANDIDATE)
employer_required = role_required(User.Role.EMPLOYER)


def safe_next(request, fallback):
    target = request.POST.get("next") or request.GET.get("next")
    if target and url_has_allowed_host_and_scheme(target, {request.get_host()}, require_https=request.is_secure()):
        return target
    return fallback


def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:home")
    form = LoginForm(request, request.POST or None)
    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        # Two limits: per account (stops password guessing) and per visitor (stops spraying many accounts).
        # Only failed attempts are counted, so signing in often never locks out a real user.
        limits = [(f"login-email:{email}", 8), (f"login-ip:{client_ip(request)}", 30)]
        if any(limit_reached(key, limit) for key, limit in limits):
            return render(request, "429.html", status=429)
        if form.is_valid():
            login(request, form.user)
            return redirect(safe_next(request, "/account/"))
        for key, limit in limits:
            too_many(key, limit, 900)
    return render(request, "accounts/login.html", {"form": form, "next": safe_next(request, "")})


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, "You have signed out.")
    return redirect("core:home")


def register_choice(request):
    return render(request, "accounts/register_choice.html")


@rate_limit("register", limit=10)
def register_candidate(request):
    if request.user.is_authenticated:
        return redirect("accounts:home")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.create_user(User.Role.CANDIDATE)
        CandidateProfile.objects.create(user=user)
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(request, "Your account is ready. Add your resume so you can apply in one step.")
        return redirect(safe_next(request, "/account/profile/"))
    return render(request, "accounts/register.html", {
        "form": form, "kind": "candidate", "next": safe_next(request, ""),
    })


@rate_limit("register", limit=10)
def register_employer(request):
    if request.user.is_authenticated:
        return redirect("accounts:home")
    form = EmployerRegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        user = form.create_user(User.Role.EMPLOYER)
        EmployerProfile.objects.create(
            user=user, company_name=data["company_name"], website=data["website"],
            location=data["location"], contact_phone=data["contact_phone"],
        )
        notify_staff("New employer to verify", f"{data['company_name']} registered and is awaiting verification.")
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        messages.success(request, "Account created. We verify every employer before vacancies can go live.")
        return redirect("accounts:employer")
    return render(request, "accounts/register.html", {"form": form, "kind": "employer"})


@login_required
def account_home(request):
    if request.user.is_staff:
        return redirect("admin:index")
    if request.user.role == User.Role.EMPLOYER:
        return redirect("accounts:employer")
    return redirect("accounts:profile")


@candidate_required
def profile(request):
    candidate, _ = CandidateProfile.objects.get_or_create(user=request.user)
    form = CandidateProfileForm(request.POST or None, request.FILES or None, instance=candidate)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {
        "form": form,
        "candidate": candidate,
        "applications": request.user.applications.select_related("job"),
        "appointments": Appointment.objects.filter(user=request.user),
    })


@employer_required
def employer_dashboard(request):
    employer = get_object_or_404(EmployerProfile, user=request.user)
    form = EmployerProfileForm(request.POST or None, instance=employer)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company details saved.")
        return redirect("accounts:employer")
    applications = Application.objects.filter(job__employer=employer).select_related("job", "candidate")
    return render(request, "accounts/employer_dashboard.html", {
        "employer": employer,
        "form": form,
        "jobs": employer.jobs.all(),
        "applications": applications,
    })


@login_required
def export_data(request):
    """Give the signed-in user a copy of the personal data held about them."""
    user = request.user
    data = {
        "account": {"name": user.full_name, "email": user.email, "role": user.role,
                    "joined": user.date_joined.isoformat(),
                    "consent_at": user.consent_at.isoformat() if user.consent_at else None},
        "applications": [
            {"job": a.job.title, "employer": a.job.employer_name, "status": a.get_status_display(),
             "cover_note": a.cover_note, "submitted": a.created_at.isoformat()}
            for a in user.applications.select_related("job")
        ],
        "appointments": [
            {"reference": a.reference, "service": a.get_service_display(), "date": a.preferred_date.isoformat(),
             "description": a.message}
            for a in Appointment.objects.filter(user=user)
        ],
    }
    candidate = CandidateProfile.objects.filter(user=user).first()
    if candidate:
        data["profile"] = {field: getattr(candidate, field) for field in
                           ["phone", "location", "headline", "experience_years", "skills", "education", "resume_name"]}
    employer = EmployerProfile.objects.filter(user=user).first()
    if employer:
        data["company"] = {field: getattr(employer, field) for field in
                           ["company_name", "website", "location", "contact_phone", "about"]}
    response = JsonResponse(data, json_dumps_params={"indent": 2})
    response["Content-Disposition"] = 'attachment; filename="gcb-my-data.json"'
    return response


@login_required
@require_POST
def request_deletion(request):
    obj, created = DataRequest.objects.get_or_create(
        email=request.user.email, request_type=DataRequest.Type.DELETION, status=DataRequest.Status.NEW,
        defaults={"name": request.user.full_name, "message": "Requested from the signed-in account."},
    )
    if created:
        notify_staff("Account deletion requested", f"Reference {obj.reference}. Review it in the admin panel.")
    messages.success(request, f"Deletion request recorded. Reference {obj.reference}.")
    return redirect("accounts:home")


def _serve_private(file_field, download_name):
    if not file_field:
        raise Http404
    try:
        handle = file_field.open("rb")
    except FileNotFoundError:
        raise Http404
    return FileResponse(handle, as_attachment=True, filename=download_name or "resume")


@login_required
def application_resume(request, pk):
    application = get_object_or_404(Application.objects.select_related("job__employer"), pk=pk)
    user = request.user
    employer = application.job.employer
    allowed = (
        application.candidate_id == user.pk
        or (user.is_staff and user.has_perm("careers.view_application"))
        or (employer is not None and employer.user_id == user.pk and employer.is_verified
            and application.status != Application.Status.WITHDRAWN)
    )
    if not allowed:
        raise Http404  # do not reveal that the file exists
    return _serve_private(application.resume, application.resume_name)


@login_required
def profile_resume(request, pk):
    candidate = get_object_or_404(CandidateProfile, pk=pk)
    user = request.user
    if not (candidate.user_id == user.pk or (user.is_staff and user.has_perm("accounts.view_candidateprofile"))):
        raise Http404
    return _serve_private(candidate.resume, candidate.resume_name)
