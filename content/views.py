from django.db.models import Q
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render

from careers.models import JobListing
from core.views import json_ld

from .models import Article, ArticleCategory, Destination, Service


def _service_page(request, key, extra=None):
    service = get_object_or_404(Service, key=key, is_published=True)
    context = {"service": service, "others": Service.objects.filter(is_published=True).exclude(pk=service.pk)}
    context.update(extra or {})
    return render(request, f"content/services/{key}.html", context)


def recruitment(request):
    return _service_page(request, "recruitment", {"jobs": JobListing.objects.public()[:3]})


def education(request):
    return _service_page(request, "education", {"destinations": Destination.objects.filter(is_published=True)})


def counselling(request):
    return _service_page(request, "counselling")


def corporate(request):
    return _service_page(request, "corporate")


def global_opportunities(request):
    return _service_page(request, "international", {
        "destinations": Destination.objects.filter(is_published=True),
    })


def development(request):
    return _service_page(request, "development")


def international_education(request):
    return render(request, "content/international_education.html", {
        "destinations": Destination.objects.filter(is_published=True),
    })


def destination(request, slug):
    item = get_object_or_404(Destination, slug=slug, is_published=True)
    return render(request, "content/destination.html", {
        "destination": item,
        "others": Destination.objects.filter(is_published=True).exclude(pk=item.pk),
    })


def resources(request, slug=None):
    articles = Article.objects.published()
    category = None
    if slug:
        category = get_object_or_404(ArticleCategory, slug=slug)
        articles = articles.filter(category=category)
    q = request.GET.get("q", "").strip()[:80]
    if q:
        articles = articles.filter(Q(title__icontains=q) | Q(summary__icontains=q) | Q(body__icontains=q))
    return render(request, "content/resources.html", {
        "page": Paginator(articles, 9).get_page(request.GET.get("page")),
        "categories": ArticleCategory.objects.all(),
        "category": category,
        "q": q,
    })


def article(request, slug):
    item = get_object_or_404(Article.objects.published(), slug=slug)
    data = {
        "@context": "https://schema.org", "@type": "Article", "headline": item.title,
        "description": item.summary, "datePublished": item.published_at.date().isoformat(),
        "dateModified": item.updated_at.date().isoformat(),
        "publisher": {"@type": "Organization", "name": "Global Career Bureau"},
    }
    return render(request, "content/article.html", {
        "article": item,
        "related": Article.objects.published().filter(category=item.category).exclude(pk=item.pk)[:3],
        "structured_data": json_ld(data),
    })
