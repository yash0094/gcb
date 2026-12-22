from django.conf import settings
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from careers.models import JobListing
from content.models import Article, Destination


class BaseSitemap(Sitemap):
    @property
    def protocol(self):
        return "https" if settings.SITE_URL.startswith("https") else "http"


class StaticPages(BaseSitemap):
    changefreq = "monthly"

    def items(self):
        return [
            "core:home", "core:about", "core:mission", "core:team", "core:faq", "careers:list",
            "content:recruitment", "content:education", "content:international_education",
            "content:counselling", "content:corporate", "content:global", "content:development",
            "content:resources", "enquiries:contact", "enquiries:book", "enquiries:employer",
            "enquiries:partner", "core:privacy", "core:terms", "core:cookies", "core:disclaimer",
        ]

    def location(self, item):
        return reverse(item)


class Articles(BaseSitemap):
    def items(self):
        return Article.objects.published()

    def lastmod(self, obj):
        return obj.updated_at


class Destinations(BaseSitemap):
    def items(self):
        return Destination.objects.filter(is_published=True)


class Jobs(BaseSitemap):
    changefreq = "daily"

    def items(self):
        return JobListing.objects.public().filter(is_demo=False)


SITEMAPS = {"pages": StaticPages, "articles": Articles, "destinations": Destinations, "jobs": Jobs}
