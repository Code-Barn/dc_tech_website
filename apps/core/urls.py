from django.urls import path

from . import views

urlpatterns = [
    path("", views.landing_page, name="landing"),
    path("solutions/legal/", views.landing_page, {"node_path": "legal"}, name="legal_solutions"),
    path("solutions/local/", views.landing_page, {"node_path": "local"}, name="local_solutions"),
]
