from django.shortcuts import redirect, render

from content.models import Service
from core.forms import rate_limit
from core.notify import notify_staff, send

from .forms import (AppointmentForm, ContactForm, DataRequestForm, EducationEnquiryForm, EmployerEnquiryForm,
                    PartnerForm, ServiceRequestForm)


def _initial(request):
    user = request.user
    return {"name": user.full_name, "email": user.email} if user.is_authenticated else {}


def _finish(request, obj, kind):
    """Save succeeded: alert staff, acknowledge the sender and show the reference."""
    notify_staff(f"New {kind}", f"Reference {obj.reference}. Open the admin panel to view it.")
    emailed = send(obj.email, f"We received your {kind} ({obj.reference})",
                   f"Thank you. Your reference is {obj.reference}. Keep it for any follow-up.")
    request.session["receipt"] = {"reference": obj.reference, "kind": kind, "emailed": emailed}
    return redirect("enquiries:thank_you")


def _enquiry(request, form_class, template, kind, extra=None, before_save=None):
    form = form_class(request.POST or None, initial=_initial(request))
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        if before_save:
            before_save(obj)
        obj.save()
        # Without real email delivery the console backend "succeeds"; never claim an email went out.
        return _finish(request, obj, kind)
    return render(request, template, {"form": form, **(extra or {})})


@rate_limit("contact")
def contact(request):
    return _enquiry(request, ContactForm, "enquiries/contact.html", "enquiry")


@rate_limit("employer-enquiry")
def employer(request):
    return _enquiry(request, EmployerEnquiryForm, "enquiries/employer.html", "employer enquiry")


@rate_limit("education-enquiry")
def education(request):
    return _enquiry(request, EducationEnquiryForm, "enquiries/education.html", "education enquiry")


@rate_limit("partner-enquiry")
def partner(request):
    return _enquiry(request, PartnerForm, "enquiries/partner.html", "partnership enquiry")


@rate_limit("service-request")
def service_request(request):
    services = Service.objects.filter(is_published=True)
    chosen = services.filter(key=request.GET.get("service", "")).first()

    def attach(obj):
        obj.service_name = chosen.title if chosen else "General"

    return _enquiry(request, ServiceRequestForm, "enquiries/service_request.html", "service request",
                    extra={"chosen": chosen}, before_save=attach)


@rate_limit("appointment")
def book(request):
    def attach(obj):
        if request.user.is_authenticated:
            obj.user = request.user

    return _enquiry(request, AppointmentForm, "enquiries/book.html", "appointment request", before_save=attach)


@rate_limit("data-request", limit=5)
def data_request(request):
    form = DataRequestForm(request.POST or None, initial=_initial(request))
    if request.method == "POST" and form.is_valid():
        # Never auto-verified: accounts do not yet prove ownership of an email address.
        obj = form.save()
        return _finish(request, obj, "privacy request")
    return render(request, "enquiries/data_request.html", {"form": form})


def thank_you(request):
    receipt = request.session.get("receipt")
    if not receipt:
        return redirect("core:home")
    return render(request, "enquiries/thank_you.html", {"receipt": receipt})
