from rest_framework import generics

from .models import GlossaryTerm, StixObject
from .serializers import GlossaryTermSerializer, StixObjectSerializer


class AttackPatternListAPIView(generics.ListAPIView):
    serializer_class = StixObjectSerializer
    queryset = StixObject.objects.filter(
        source="enterprise-attack",
        object_type="attack-pattern",
    ).order_by("name")
    search_fields = ("name", "description", "stix_id")


class CapecListAPIView(generics.ListAPIView):
    serializer_class = StixObjectSerializer
    queryset = StixObject.objects.filter(
        source="capec",
        object_type="attack-pattern",
    ).order_by("name")
    search_fields = ("name", "description", "stix_id")


class GlossaryListAPIView(generics.ListAPIView):
    serializer_class = GlossaryTermSerializer
    queryset = GlossaryTerm.objects.order_by("term", "category")
    search_fields = ("term", "definition", "category", "entry_type")