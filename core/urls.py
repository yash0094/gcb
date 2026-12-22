from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("about/mission-and-vision/", views.mission, name="mission"),
    path("about/leadership/", views.team, name="team"),
    path("faq/", views.faq, name="faq"),
    path("privacy-policy/", views.legal_page, {"slug": "privacy-policy"}, name="privacy"),
    path("terms-and-conditions/", views.legal_page, {"slug": "terms-and-conditions"}, name="terms"),
    path("cookie-policy/", views.legal_page, {"slug": "cookie-policy"}, name="cookies"),
    path("disclaimer/", views.legal_page, {"slug": "disclaimer"}, name="disclaimer"),
]
