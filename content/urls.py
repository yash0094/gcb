from django.urls import path

from . import views

app_name = "content"

urlpatterns = [
    path("recruitment/", views.recruitment, name="recruitment"),
    path("education/", views.education, name="education"),
    path("education/international/", views.international_education, name="international_education"),
    path("education/destinations/<slug:slug>/", views.destination, name="destination"),
    path("career-counselling/", views.counselling, name="counselling"),
    path("corporate-solutions/", views.corporate, name="corporate"),
    path("global-opportunities/", views.global_opportunities, name="global"),
    path("professional-development/", views.development, name="development"),
    path("resources/", views.resources, name="resources"),
    path("resources/category/<slug:slug>/", views.resources, name="category"),
    path("resources/<slug:slug>/", views.article, name="article"),
]
