from django.conf import settings
from django.contrib import messages
from django.core.files.base import ContentFile
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import BigIntegerField, Case, F, Q, Value, When
from django.db.models.functions import Cast, Coalesce
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from accounts.models import CandidateProfile, EmployerProfile
from accounts.views import candidate_required, employer_required
from core.forms import rate_limit
from core.notify import notify_staff, send
from core.views import json_ld

from .forms import ApplicationForm, ApplicationStatusForm, EmployerJobForm, JobSearchForm
from .models import INDUSTRIES, Application, JobListing


def filter_jobs(jobs, data):
    if q := data.get("q"):
        jobs = jobs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(employer_name__icontains=q))
    if location := data.get("location"):
        jobs = jobs.filter(Q(city__icontains=location) | Q(country__icontains=location))
    for field, lookup in [("industry", "industry"), ("job_type", "job_type"),
                          ("experience", "experience_level"), ("mode", "work_mode")]:
        if data.get(field):
            jobs = jobs.filter(**{lookup: data[field]})

    low, high = data.get("salary_min"), data.get("salary_max")
    if low is not None or high is not None:
        # Compare like with like: INR only, monthly pay converted to a year.
        def yearly(expression):
            amount = Cast(expression, BigIntegerField())  # large monthly figures must not overflow
            return Case(When(salary_period="month", then=amount * Value(12, output_field=BigIntegerField())),
                        default=amount, output_field=BigIntegerField())

        jobs = (
            jobs.filter(salary_currency="INR")
            .exclude(salary_min__isnull=True, salary_max__isnull=True)
            .annotate(annual_low=yearly(Coalesce(F("salary_min"), F("salary_max"))),
                      annual_high=yearly(Coalesce(F("salary_max"), F("salary_min"))))
        )
        if low is not None:
            jobs = jobs.filter(annual_high__gte=low)
        if high is not None:
            jobs = jobs.filter(annual_low__lte=high)
    return jobs


def job_list(request):
    form = JobSearchForm(request.GET or None)
    jobs = JobListing.objects.public()
    if form.is_bound:
        form.is_valid()  # invalid values are dropped from cleaned_data and reported beside the field
        jobs = filter_jobs(jobs, form.cleaned_data)
    page = Paginator(jobs, 10).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "careers/list.html", {
        "form": form, "page": page, "query": query.urlencode(), "industries": INDUSTRIES,
    })


def _public_job(pk):
    return get_object_or_404(JobListing.objects.public(), pk=pk)


def job_detail(request, slug, pk):
    job = _public_job(pk)
    structured = None
    if not job.is_demo:  # never tell search engines that sample data is a real vacancy
        data = {
            "@context": "https://schema.org", "@type": "JobPosting", "title": job.title,
            "description": job.description, "datePosted": (job.published_at or timezone.now()).date().isoformat(),
            "validThrough": job.valid_through.isoformat(),
            "hiringOrganization": {"@type": "Organization", "name": job.employer_name},
            "jobLocation": {"@type": "Place", "address": {
                "@type": "PostalAddress", "addressLocality": job.city, "addressCountry": job.country}},
            "employmentType": {"full_time": "FULL_TIME", "part_time": "PART_TIME", "contract": "CONTRACTOR",
                               "internship": "INTERN", "temporary": "TEMPORARY"}[job.job_type],
        }
        if job.work_mode == "remote":
            data["jobLocationType"] = "TELECOMMUTE"
            data["applicantLocationRequirements"] = {"@type": "Country", "name": job.country}
        structured = json_ld(data)
    applied = (request.user.is_authenticated
               and Application.objects.filter(job=job, candidate=request.user).exists())
    return render(request, "careers/detail.html", {
        "job": job, "applied": applied, "structured_data": structured,
        "can_apply": not job.is_demo or settings.ALLOW_DEMO_APPLICATIONS,
    })


@candidate_required
@rate_limit("apply", limit=20)
def apply(request, pk):
    job = _public_job(pk)
    if job.is_demo and not settings.ALLOW_DEMO_APPLICATIONS:
        raise Http404
    if Application.objects.filter(job=job, candidate=request.user).exists():
        messages.info(request, "You have already applied for this position.")
        return redirect("accounts:profile")

    candidate, _ = CandidateProfile.objects.get_or_create(user=request.user)
    form = ApplicationForm(request.POST or None, request.FILES or None,
                           saved_resume=candidate.resume_name if candidate.resume else None)
    if request.method == "POST" and form.is_valid():
        upload = form.cleaned_data.get("resume")
        if upload:
            content, name = upload, upload.name
        else:
            # Copy, so later profile edits do not change what the employer received.
            with candidate.resume.open("rb") as handle:
                content, name = ContentFile(handle.read()), candidate.resume_name
        application = Application(job=job, candidate=request.user, resume_name=name[:200],
                                  cover_note=form.cleaned_data["cover_note"], consent_at=timezone.now())
        application.resume.save(name, content, save=False)
        try:
            with transaction.atomic():
                application.save()
        except IntegrityError:
            application.resume.delete(save=False)
            return redirect("accounts:profile")

        send(request.user.email, f"Application received: {job.title}",
             f"We have recorded your application to {job.employer_name}. Track it in your account.")
        if job.employer:
            send(job.employer.user.email, f"New application: {job.title}",
                 "A candidate has applied. Sign in to your employer dashboard to review it.")
        notify_staff("New job application", f"{job.title} at {job.employer_name}.")
        messages.success(request, "Application submitted. Its status appears below.")
        return redirect("accounts:profile")
    return render(request, "careers/apply.html", {"job": job, "form": form})


@candidate_required
@require_POST
def withdraw(request, pk):
    application = get_object_or_404(Application, pk=pk, candidate=request.user)
    application.status = Application.Status.WITHDRAWN
    application.save(update_fields=["status", "updated_at"])
    messages.success(request, "Application withdrawn.")
    return redirect("accounts:profile")


@employer_required
def job_edit(request, pk=None):
    employer = get_object_or_404(EmployerProfile, user=request.user)
    if not employer.is_verified:
        messages.info(request, "Vacancies can be submitted once we have verified your company.")
        return redirect("accounts:employer")
    job = get_object_or_404(JobListing, pk=pk, employer=employer) if pk else JobListing(employer=employer)
    job.employer_name = employer.company_name
    form = EmployerJobForm(request.POST or None, instance=job)
    if request.method == "POST":
        # Employer changes always go back to GCB review before they appear publicly.
        job.status = JobListing.Status.PENDING
        if form.is_valid():
            form.save()
            notify_staff("Vacancy awaiting review", f"{job.title} from {employer.company_name}.")
            messages.success(request, "Submitted for review. It will appear once our team approves it.")
            return redirect("accounts:employer")
    return render(request, "careers/job_form.html", {"form": form, "is_new": pk is None})


@employer_required
@require_POST
def job_close(request, pk):
    job = get_object_or_404(JobListing, pk=pk, employer__user=request.user)
    job.status = JobListing.Status.CLOSED
    job.save(update_fields=["status", "updated_at"])
    messages.success(request, "Vacancy closed.")
    return redirect("accounts:employer")


@employer_required
def employer_application(request, pk):
    application = get_object_or_404(
        Application.objects.select_related("job__employer", "candidate"), pk=pk,
        job__employer__user=request.user, job__employer__status=EmployerProfile.Status.APPROVED,
    )
    withdrawn = application.status == Application.Status.WITHDRAWN
    form = ApplicationStatusForm(request.POST or None, initial={"status": application.status})
    if request.method == "POST" and not withdrawn and form.is_valid():
        application.status = form.cleaned_data["status"]
        application.save(update_fields=["status", "updated_at"])
        send(application.candidate.email, f"Application update: {application.job.title}",
             "The status of your application has changed. Sign in to your account to see it.")
        messages.success(request, "Status updated.")
        return redirect("careers:employer_application", pk=application.pk)
    return render(request, "careers/employer_application.html", {
        "application": application, "form": form, "withdrawn": withdrawn,
    })
