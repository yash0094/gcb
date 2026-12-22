"""Load starting content. Safe to run repeatedly: it never overwrites edits made in the admin."""
from django.core.management import call_command
from django.core.management.base import BaseCommand

from content.models import FAQ, Article, ArticleCategory, Destination, Page, Service
from core.models import SiteSettings
from core.seed_data import ARTICLES, CATEGORIES, DESTINATIONS, FAQS, PAGES, SERVICES


class Command(BaseCommand):
    help = "Load services, destinations, articles, FAQs, policy drafts and staff roles."

    def handle(self, *args, **options):
        SiteSettings.objects.get_or_create(pk=1, defaults={
            "phone": "+91 87223 75898, +91 90351 91643",
            "contact_email": "globalcareerbereau@gmail.com",
            "instagram_url": "https://www.instagram.com/global.career.bereau",
            "whatsapp_url": "https://chat.whatsapp.com/FYB9rg6L4mb34NFLfg4Kj1",
            "hero_heading": "Find your next job with Global Career Bureau.",
            "hero_statement": "Browse openings in India and overseas, join our WhatsApp group, and get support with your resume and documents. We never guarantee jobs, salaries or visas.",
        })
        for order, data in enumerate(SERVICES, 1):
            Service.objects.get_or_create(key=data["key"], defaults={**data, "order": order})
        for order, data in enumerate(DESTINATIONS, 1):
            Destination.objects.get_or_create(slug=data["slug"], defaults={**data, "order": order})
        categories = {}
        for order, (slug, name) in enumerate(CATEGORIES, 1):
            categories[slug], _ = ArticleCategory.objects.get_or_create(slug=slug,
                                                                        defaults={"name": name, "order": order})
        for data in ARTICLES:
            Article.objects.get_or_create(slug=data["slug"], defaults={
                **data, "category": categories[data["category"]], "status": "published"})
        for order, (question, answer) in enumerate(FAQS, 1):
            FAQ.objects.get_or_create(question=question, defaults={"answer": answer, "order": order})
        for slug, title, body in PAGES:
            Page.objects.get_or_create(slug=slug, defaults={"title": title, "body": body})
        call_command("createcachetable", verbosity=0)
        call_command("setup_roles", stdout=self.stdout)
        self.stdout.write("Content ready.")
