from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("attack/", views.attack_matrix, name="attack-matrix"),
    path("attack/patterns/", views.attack_list, name="attack-list"),
    path("capec/", views.capec_list, name="capec-list"),
    path("glossary/", views.glossary_list, name="glossary-list"),
    path(
    "attack/techniques/<int:pk>/",
    views.attack_detail,
    name="attack-detail",
    ),
    path("capec/<int:pk>/", views.capec_detail, name="capec-detail"),
]