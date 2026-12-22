from django.conf import settings
from django.contrib.auth import views as auth_views
from django.shortcuts import render
from django.urls import path, reverse_lazy

from core.forms import rate_limit

from . import views

app_name = "accounts"


@rate_limit("password-reset", limit=5)
def password_reset(request):
    if not settings.EMAIL_CONFIGURED:
        return render(request, "accounts/password_reset_unavailable.html")
    return auth_views.PasswordResetView.as_view(
        template_name="accounts/password_reset.html",
        email_template_name="accounts/password_reset_email.txt",
        subject_template_name="accounts/password_reset_subject.txt",
        success_url=reverse_lazy("accounts:password_reset_done"),
        extra_email_context={"site_url": settings.SITE_URL},
    )(request)


urlpatterns = [
    path("", views.account_home, name="home"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register_choice, name="register"),
    path("register/candidate/", views.register_candidate, name="register_candidate"),
    path("register/employer/", views.register_employer, name="register_employer"),
    path("profile/", views.profile, name="profile"),
    path("employer/", views.employer_dashboard, name="employer"),
    path("export/", views.export_data, name="export"),
    path("delete-request/", views.request_deletion, name="delete_request"),
    path("resume/application/<int:pk>/", views.application_resume, name="application_resume"),
    path("resume/profile/<int:pk>/", views.profile_resume, name="profile_resume"),
    path("password-change/", auth_views.PasswordChangeView.as_view(
        template_name="accounts/password_change.html",
        success_url=reverse_lazy("accounts:password_changed")), name="password_change"),
    path("password-change/done/", auth_views.PasswordChangeDoneView.as_view(
        template_name="accounts/password_changed.html"), name="password_changed"),
    path("password-reset/", password_reset, name="password_reset"),
    path("password-reset/sent/", auth_views.PasswordResetDoneView.as_view(
        template_name="accounts/password_reset_done.html"), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(
        template_name="accounts/password_reset_confirm.html",
        success_url=reverse_lazy("accounts:password_reset_complete")), name="password_reset_confirm"),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(
        template_name="accounts/password_reset_complete.html"), name="password_reset_complete"),
]
