from django.conf import settings

from .models import SiteImage, SiteSettings

NAV = [
    ("Home", "/"),
    ("About GCB", "/about/"),
    ("Careers", "/careers/"),
    ("Education", "/education/"),
    ("Career Counselling", "/career-counselling/"),
    ("Corporate Solutions", "/corporate-solutions/"),
    ("Global Opportunities", "/global-opportunities/"),
    ("Contact", "/contact/"),
]


def site(request):
    path = request.path
    return {
        "site": SiteSettings.load(),
        "photos": SiteImage.resolve(),
        "nav": [(label, url, path == url if url == "/" else path.startswith(url)) for label, url in NAV],
        "email_configured": settings.EMAIL_CONFIGURED,
        "canonical_url": settings.SITE_URL + path,
        "site_url": settings.SITE_URL,
        "preview": settings.PREVIEW,
    }
