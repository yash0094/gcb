from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils.html import format_html

from core.notify import send

from .models import Application, JobListing


@admin.register(JobListing)
class JobListingAdmin(admin.ModelAdmin):
    list_display = ("title", "employer_name", "city", "country", "industry", "status", "is_demo", "published_at")
    list_filter = ("status", "is_demo", "industry", "job_type", "work_mode")
    search_fields = ("title", "employer_name", "city", "country")
    readonly_fields = ("published_at", "created_at", "updated_at")
    actions = ["publish", "close"]

    @admin.action(description="Approve and publish selected jobs", permissions=["change"])
    def publish(self, request, queryset):
        published = 0
        for job in queryset:
            job.status = JobListing.Status.PUBLISHED
            try:
                job.full_clean()
            except ValidationError as error:
                self.message_user(request, f"{job}: {' '.join(error.messages)}", messages.ERROR)
                continue
            job.save()
            published += 1
        self.message_user(request, f"{published} job(s) published.", messages.SUCCESS)

    @admin.action(description="Close selected jobs", permissions=["change"])
    def close(self, request, queryset):
        queryset.update(status=JobListing.Status.CLOSED)


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("candidate", "job", "status", "resume_link", "created_at")
    list_filter = ("status", "job__industry")
    search_fields = ("candidate__full_name", "candidate__email", "job__title", "job__employer_name")
    readonly_fields = ("job", "candidate", "resume_link", "resume_name", "cover_note", "consent_at", "created_at")
    fields = ("job", "candidate", "resume_link", "cover_note", "status", "staff_notes", "consent_at", "created_at")

    def has_add_permission(self, request):
        return False  # applications come from candidates, with their consent

    @admin.display(description="Resume")
    def resume_link(self, obj):
        if not obj.pk or not obj.resume:
            return "-"
        return format_html('<a href="{}">Download</a>', reverse("accounts:application_resume", args=[obj.pk]))

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if "status" in form.changed_data:
            send(obj.candidate.email, f"Application update: {obj.job.title}",
                 "The status of your application has changed. Sign in to your account to see it.")
