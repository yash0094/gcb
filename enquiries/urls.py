from django.urls import path

from . import views

app_name = "enquiries"

urlpatterns = [
    path("contact/", views.contact, name="contact"),
    path("hire-with-gcb/", views.employer, name="employer"),
    path("education/enquiry/", views.education, name="education"),
    path("partner-with-us/", views.partner, name="partner"),
    path("request-service/", views.service_request, name="service_request"),
    path("book-a-consultation/", views.book, name="book"),
    path("privacy-request/", views.data_request, name="data_request"),
    path("thank-you/", views.thank_you, name="thank_you"),
]
