from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.urls import reverse
from django.utils.html import format_html

from core.notify import send

from .models import CandidateProfile, EmployerProfile, User


class GCBUserCreationForm(AdminUserCreationForm):
    class Meta:
        model = User
        fields = ("email", "full_name", "role")


class GCBUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = "__all__"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    add_form = GCBUserCreationForm
    form = GCBUserChangeForm
    ordering = ("email",)
    list_display = ("email", "full_name", "role", "is_staff", "is_active", "date_joined")
    list_filter = ("role", "is_staff", "is_active")
    search_fields = ("email", "full_name")
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Details", {"fields": ("full_name", "role", "consent_at", "consent_version")}),
        ("Access", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Dates", {"fields": ("last_login", "date_joined")}),
    )
    add_fieldsets = ((None, {"classes": ("wide",), "fields": (
        "email", "full_name", "role", "is_staff", "usable_password", "password1", "password2")}),)


@admin.register(CandidateProfile)
class CandidateProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "location", "experience_years", "resume_link", "updated_at")
    search_fields = ("user__full_name", "user__email", "skills", "location")
    readonly_fields = ("user", "resume_link", "resume_name", "updated_at")
    exclude = ("resume",)

    @admin.display(description="Resume")
    def resume_link(self, obj):
        if not obj.pk or not obj.resume:
            return "-"
        return format_html('<a href="{}">Download</a>', reverse("accounts:profile_resume", args=[obj.pk]))


@admin.register(EmployerProfile)
class EmployerProfileAdmin(admin.ModelAdmin):
    list_display = ("company_name", "location", "status", "user", "created_at")
    list_filter = ("status",)
    search_fields = ("company_name", "user__email")
    actions = ["verify", "suspend"]

    @admin.action(description="Verify selected employers", permissions=["change"])
    def verify(self, request, queryset):
        count = 0
        for employer in queryset.exclude(status=EmployerProfile.Status.APPROVED):
            employer.status = EmployerProfile.Status.APPROVED
            employer.save(update_fields=["status"])
            send(employer.user.email, "Your employer account is verified",
                 "You can now submit vacancies for review from your employer dashboard.")
            count += 1
        self.message_user(request, f"{count} employer(s) verified.", messages.SUCCESS)

    @admin.action(description="Suspend selected employers and close their jobs", permissions=["change"])
    def suspend(self, request, queryset):
        for employer in queryset:
            employer.status = EmployerProfile.Status.SUSPENDED
            employer.save(update_fields=["status"])
            employer.jobs.update(status="closed")
        self.message_user(request, "Selected employers suspended.", messages.SUCCESS)
