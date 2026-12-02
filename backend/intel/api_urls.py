from django.urls import path

from .api_views import (
    AttackPatternListAPIView,
    CapecListAPIView,
    GlossaryListAPIView,
)

urlpatterns = [
    path("attack-patterns/", AttackPatternListAPIView.as_view(), name="api-attack-patterns"),
    path("capec/", CapecListAPIView.as_view(), name="api-capec"),
    path("glossary/", GlossaryListAPIView.as_view(), name="api-glossary"),
]