import json

from django.conf import settings
from django.http import HttpResponse, HttpResponseServerError
from django.shortcuts import render
from django.template import loader
from django.utils.safestring import mark_safe

from careers.models import INDUSTRIES, JobListing
from careers.forms import JobSearchForm
from content.models import FAQ, Article, Destination, Page, Service, TeamMember


def json_ld(data):
    """Serialise structured data safely for a <script type="application/ld+json"> block."""
    return mark_safe(json.dumps(data).replace("<", "\\u003c"))


WHY_POINTS = [
    ("layers", "Integrated Career Services", "Jobs, study options and counselling are handled in one place, so advice "
     "about one takes the others into account."),
    ("user-round", "Personalised Professional Guidance", "Guidance starts from your goals, background and "
     "constraints rather than a fixed package."),
    ("graduation-cap", "Education and Career Pathways", "We look at where a course can lead, not only at whether "
     "you can get in."),
    ("handshake", "Employer and Institutional Connections", "Employers and institutions can work with us through "
     "a clear enquiry and review process."),
    ("globe", "International Perspective", "Options in India and abroad are weighed side by side, with official "
     "sources for rules that change."),
    ("shield-check", "Commitment to Professional Standards", "No guaranteed jobs, admissions or visas. Terms in "
     "writing before any payment."),
]

PROCESS_STEPS = [
    ("Discover", "Understand individual goals."),
    ("Assess", "Identify suitable opportunities and pathways."),
    ("Plan", "Develop a personalised direction."),
    ("Connect", "Connect with relevant employers or institutions."),
    ("Progress", "Support the next stage of professional development."),
]


def home(request):
    organisation = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": "Global Career Bureau",
        "alternateName": "GCB",
        "slogan": "Live Your Dreams With Career",
        "url": settings.SITE_URL + "/",
        "logo": settings.SITE_URL + "/static/img/logo-mark.png",
    }
    return render(request, "core/home.html", {
        "services": Service.objects.filter(is_published=True),
        "search_form": JobSearchForm(),
        "industries": INDUSTRIES,
        "jobs": JobListing.objects.public()[:6],
        "destinations": Destination.objects.filter(is_published=True),
        "articles": Article.objects.published()[:3],
        "why_points": WHY_POINTS,
        "process_steps": PROCESS_STEPS,
        "structured_data": json_ld(organisation),
    })


def about(request):
    return render(request, "core/about.html", {"why_points": WHY_POINTS, "process_steps": PROCESS_STEPS})


def mission(request):
    return render(request, "core/mission.html")


def team(request):
    return render(request, "core/team.html", {"members": TeamMember.objects.filter(is_published=True)})


def faq(request):
    faqs = list(FAQ.objects.filter(is_published=True))
    data = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f.question, "acceptedAnswer": {"@type": "Answer", "text": f.answer}}
            for f in faqs
        ],
    }
    return render(request, "core/faq.html", {"faqs": faqs, "structured_data": json_ld(data)})


def legal_page(request, slug):
    page = Page.objects.filter(slug=slug).first()
    if page is None:
        return error_404(request, None)
    return render(request, "core/legal.html", {"page": page})


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /account/",
        "Disallow: /thank-you/",
        f"Sitemap: {settings.SITE_URL}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


def error_403(request, exception=None):
    return render(request, "403.html", status=403)


def error_404(request, exception=None):
    return render(request, "404.html", status=404)


def error_500(request):
    # Rendered without context processors, so it still works when the database is down.
    return HttpResponseServerError(loader.get_template("500.html").render())
