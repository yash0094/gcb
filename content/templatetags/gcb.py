from functools import lru_cache

from django import template
from django.conf import settings
from django.db.models import Count
from django.utils.html import escape
from django.utils.safestring import mark_safe

register = template.Library()


@lru_cache(maxsize=64)
def _icon_source(name):
    svg = (settings.BASE_DIR / "static" / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    svg = svg[svg.index("<svg"):]
    return svg.replace("<svg", '<svg aria-hidden="true" focusable="false"', 1)


@register.simple_tag
def icon(name):
    return mark_safe(_icon_source(name))


@register.filter
def prose(text):
    """Tiny safe formatter: '## ' headings, '- ' bullets, blank line between paragraphs. All input is escaped."""
    html, bullets, paragraph = [], [], []

    def flush():
        if paragraph:
            html.append(f"<p>{' '.join(paragraph)}</p>")
            paragraph.clear()
        if bullets:
            html.append("<ul>" + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>")
            bullets.clear()

    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            flush()
        elif line.startswith("## "):
            flush()
            html.append(f"<h2>{escape(line[3:])}</h2>")
        elif line.startswith("- "):
            if paragraph:
                flush()
            bullets.append(escape(line[2:]))
        else:
            if bullets:
                flush()
            paragraph.append(escape(line))
    flush()
    return mark_safe("".join(html))


@register.inclusion_tag("admin/dashboard_summary.html", takes_context=True)
def gcb_dashboard(context):
    """Work waiting for attention, limited to what this staff member is allowed to see."""
    from accounts.models import EmployerProfile
    from careers.models import Application, JobListing
    from core.models import SiteSettings
    from enquiries.models import (Appointment, ContactEnquiry, DataRequest, EducationEnquiry, EmployerEnquiry,
                                  PartnerEnquiry, ServiceRequest)

    user = context["request"].user
    queues = [
        ("Applications to review", Application, {"status": "received"}, "careers", "application"),
        ("Jobs awaiting approval", JobListing, {"status": "pending"}, "careers", "joblisting"),
        ("Employers to verify", EmployerProfile, {"status": "pending"}, "accounts", "employerprofile"),
        ("Appointment requests", Appointment, {"status": "requested"}, "enquiries", "appointment"),
        ("Contact enquiries", ContactEnquiry, {"status": "new"}, "enquiries", "contactenquiry"),
        ("Employer enquiries", EmployerEnquiry, {"status": "new"}, "enquiries", "employerenquiry"),
        ("Education enquiries", EducationEnquiry, {"status": "new"}, "enquiries", "educationenquiry"),
        ("Service requests", ServiceRequest, {"status": "new"}, "enquiries", "servicerequest"),
        ("Partner enquiries", PartnerEnquiry, {"status": "new"}, "enquiries", "partnerenquiry"),
        ("Data requests", DataRequest, {"status": "new"}, "enquiries", "datarequest"),
    ]
    cards = []
    for label, model, filters, app, name in queues:
        if user.has_perm(f"{app}.view_{name}"):
            count = model.objects.filter(**filters).aggregate(n=Count("pk"))["n"]
            key, value = next(iter(filters.items()))
            cards.append({"label": label, "count": count,
                          "url": f"/admin/{app}/{name}/?{key}__exact={value}"})

    site = SiteSettings.load()
    warnings = []
    if not settings.EMAIL_CONFIGURED:
        warnings.append("Email is not configured: no confirmations or alerts are being sent.")
    if not site.contact_email:
        warnings.append("No public contact email is set in Site settings.")
    if not site.legal_pages_reviewed:
        warnings.append("Policy pages are still marked as drafts awaiting legal review.")
    if not site.mea_rc_number:
        warnings.append("No MEA RC number: jobs outside India cannot be published.")
    if not site.grievance_officer_email:
        warnings.append("No grievance officer contact is set.")
    return {"cards": cards, "warnings": warnings}
