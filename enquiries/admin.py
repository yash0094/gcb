import csv

from django.contrib import admin, messages
from django.http import HttpResponse
from django.utils import timezone

from core.notify import send

from .erasure import erase_person
from .models import (Appointment, ContactEnquiry, DataRequest, EducationEnquiry, EmployerEnquiry, PartnerEnquiry,
                     ServiceRequest)


def _safe_cell(value):
    """Stop spreadsheet apps treating visitor input as a formula."""
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t") else text


@admin.action(description="Export selected to CSV", permissions=["view"])
def export_csv(modeladmin, request, queryset):
    fields = [f.name for f in queryset.model._meta.fields]
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{queryset.model._meta.model_name}.csv"'
    writer = csv.writer(response)
    writer.writerow(fields)
    for obj in queryset:
        writer.writerow([_safe_cell(getattr(obj, f)) for f in fields])
    return response


class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("reference", "name", "email", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("reference", "name", "email", "message")
    readonly_fields = ("reference", "consent_at", "consent_version", "marketing_opt_in", "created_at")
    actions = [export_csv]


@admin.register(ContactEnquiry)
class ContactAdmin(EnquiryAdmin):
    list_display = ("reference", "name", "subject", "status", "created_at")


@admin.register(EmployerEnquiry)
class EmployerEnquiryAdmin(EnquiryAdmin):
    list_display = ("reference", "company", "hiring_type", "name", "status", "created_at")


@admin.register(EducationEnquiry)
class EducationEnquiryAdmin(EnquiryAdmin):
    list_display = ("reference", "name", "destination", "study_level", "status", "created_at")


@admin.register(ServiceRequest)
class ServiceRequestAdmin(EnquiryAdmin):
    list_display = ("reference", "name", "service_name", "status", "created_at")


@admin.register(PartnerEnquiry)
class PartnerAdmin(EnquiryAdmin):
    list_display = ("reference", "organisation", "organisation_type", "country", "status", "created_at")


@admin.register(Appointment)
class AppointmentAdmin(EnquiryAdmin):
    list_display = ("reference", "name", "service", "preferred_date", "preferred_time", "status")
    list_filter = ("status", "service", "preferred_date")
    actions = ["confirm", "cancel", export_csv]

    def _set_status(self, request, queryset, status, subject, body_for):
        sent = total = 0
        for appointment in queryset.exclude(status=status):
            appointment.status = status
            appointment.save(update_fields=["status", "updated_at"])
            total += 1
            sent += bool(send(appointment.email, f"{subject} ({appointment.reference})", body_for(appointment)))
        from django.conf import settings
        note = f"{total} updated, {sent} emailed."
        if not settings.EMAIL_CONFIGURED:
            note = f"{total} updated. Email is not configured, so contact these clients yourself."
        self.message_user(request, note, messages.SUCCESS if settings.EMAIL_CONFIGURED else messages.WARNING)

    @admin.action(description="Confirm selected appointments", permissions=["change"])
    def confirm(self, request, queryset):
        self._set_status(
            request, queryset, Appointment.Status.CONFIRMED, "Your session is confirmed",
            lambda a: f"Date: {a.preferred_date:%d %B %Y}\nTime: {a.preferred_time:%H:%M} IST\n\n{a.meeting_details}",
        )

    @admin.action(description="Cancel selected appointments", permissions=["change"])
    def cancel(self, request, queryset):
        self._set_status(request, queryset, Appointment.Status.CANCELLED, "Your session was cancelled",
                         lambda a: "Please book another time, or reply to this message.")


@admin.register(DataRequest)
class DataRequestAdmin(admin.ModelAdmin):
    list_display = ("reference", "request_type", "email", "identity_verified", "status", "created_at")
    list_filter = ("status", "request_type")
    search_fields = ("reference", "email", "name")
    readonly_fields = ("reference", "created_at", "completed_at")
    actions = ["erase"]

    def has_erase_permission(self, request):
        return request.user.is_superuser

    @admin.action(description="Permanently erase data (verified deletion requests)", permissions=["erase"])
    def erase(self, request, queryset):
        if request.POST.get("confirm_erase") != "yes":
            from django.template.response import TemplateResponse
            return TemplateResponse(request, "admin/confirm_erase.html", {
                **self.admin_site.each_context(request), "requests": queryset, "title": "Confirm erasure",
            })
        done = 0
        for item in queryset:
            if item.request_type != DataRequest.Type.DELETION or not item.identity_verified:
                self.message_user(request, f"{item.reference}: not a verified deletion request.", messages.WARNING)
                continue
            try:
                erase_person(item.email)
            except ValueError as error:
                self.message_user(request, f"{item.reference}: {error}", messages.ERROR)
                continue
            # Keep only a minimal record that the request was honoured.
            item.name, item.message = "Erased", ""
            item.email = "erased@example.invalid"
            item.status, item.completed_at = DataRequest.Status.COMPLETED, timezone.now()
            item.save()
            done += 1
        self.message_user(request, f"{done} request(s) completed.", messages.SUCCESS)


admin.site.site_header = "Global Career Bureau administration"
admin.site.site_title = "GCB admin"
admin.site.index_title = "Work queue"
