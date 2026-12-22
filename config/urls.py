from django.conf import settings
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.shortcuts import redirect
from django.urls import include, path, re_path, reverse
from django.utils.http import urlencode
from django.views.static import serve

from core.sitemaps import SITEMAPS
from core.views import robots_txt



def admin_login(request):
    """Staff sign in through the same rate-limited page as everyone else."""
    query = urlencode({"next": request.GET.get("next") or "/admin/"})
    return redirect(f"{reverse('accounts:login')}?{query}")


urlpatterns = [
    path("admin/login/", admin_login),
    path("admin/", admin.site.urls),
    path("account/", include("accounts.urls")),
    path("", include("careers.urls")),
    path("", include("content.urls")),
    path("", include("enquiries.urls")),
    path("sitemap.xml", sitemap, {"sitemaps": SITEMAPS}, name="sitemap"),
    path("robots.txt", robots_txt, name="robots"),
    # Public images uploaded by staff. Resumes are stored elsewhere and are never served from here.
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
    path("", include("core.urls")),
]

handler403 = "core.views.error_403"
handler404 = "core.views.error_404"
handler500 = "core.views.error_500"
