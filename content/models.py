from django.db import models
from django.urls import reverse
from django.utils import timezone

from core.images import optimise_image


def lines(text):
    return [line.strip() for line in text.splitlines() if line.strip()]


class Service(models.Model):
    URL_NAMES = {
        "recruitment": "content:recruitment", "education": "content:education",
        "counselling": "content:counselling", "corporate": "content:corporate",
        "international": "content:global", "development": "content:development",
    }

    key = models.CharField(max_length=20, unique=True, choices=[(k, k.title()) for k in URL_NAMES])
    order = models.PositiveSmallIntegerField(default=0)
    title = models.CharField(max_length=120)
    summary = models.CharField(max_length=300)
    body = models.TextField(help_text="Blank lines start new paragraphs.")
    items = models.TextField(help_text="What is included. One per line.")
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title

    @property
    def item_list(self):
        return lines(self.items)

    def get_absolute_url(self):
        return reverse(self.URL_NAMES[self.key])


class Destination(models.Model):
    slug = models.SlugField(unique=True)
    order = models.PositiveSmallIntegerField(default=0)
    name = models.CharField(max_length=80)
    summary = models.CharField(max_length=250)
    overview = models.TextField()
    considerations = models.TextField(help_text="Points to check before choosing. One per line.")
    official_label = models.CharField(max_length=120, blank=True)
    official_url = models.URLField(blank=True)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    @property
    def consideration_list(self):
        return lines(self.considerations)

    def get_absolute_url(self):
        return reverse("content:destination", args=[self.slug])


class ArticleCategory(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=80)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "article categories"

    def __str__(self):
        return self.name


class ArticleQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status="published", published_at__lte=timezone.now()).select_related("category")


class Article(models.Model):
    slug = models.SlugField(unique=True, max_length=120)
    title = models.CharField(max_length=160)
    category = models.ForeignKey(ArticleCategory, on_delete=models.PROTECT, related_name="articles")
    summary = models.CharField(max_length=300)
    body = models.TextField(help_text="Plain text. Start a line with '## ' for a heading or '- ' for a bullet.")
    image = models.ImageField(upload_to="articles/", blank=True)
    image_alt = models.CharField(max_length=200, blank=True)
    author_label = models.CharField(max_length=120, default="GCB editorial")
    status = models.CharField(max_length=10, choices=[("draft", "Draft"), ("published", "Published")],
                              default="draft")
    published_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        optimise_image(self.image)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("content:article", args=[self.slug])


class FAQ(models.Model):
    question = models.CharField(max_length=200)
    answer = models.TextField()
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]
        verbose_name = "FAQ"

    def __str__(self):
        return self.question


class TeamMember(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="team/", blank=True)
    order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        optimise_image(self.photo)
        super().save(*args, **kwargs)


class Page(models.Model):
    """Editable policy pages."""

    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=120)
    body = models.TextField(help_text="Plain text. Start a line with '## ' for a heading or '- ' for a bullet.")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
