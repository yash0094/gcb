from django.urls import path

from . import views

app_name = "careers"

urlpatterns = [
    path("careers/", views.job_list, name="list"),
    path("careers/<slug:slug>-<int:pk>/", views.job_detail, name="detail"),
    path("careers/<int:pk>/apply/", views.apply, name="apply"),
    path("account/applications/<int:pk>/withdraw/", views.withdraw, name="withdraw"),
    path("account/employer/jobs/new/", views.job_edit, name="job_new"),
    path("account/employer/jobs/<int:pk>/edit/", views.job_edit, name="job_edit"),
    path("account/employer/jobs/<int:pk>/close/", views.job_close, name="job_close"),
    path("account/employer/applications/<int:pk>/", views.employer_application, name="employer_application"),
]
