from rest_framework import serializers

from .models import GlossaryTerm, StixObject


class StixObjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = StixObject
        fields = (
            "id",
            "source",
            "stix_id",
            "object_type",
            "name",
            "description",
            "data",
        )
        read_only_fields = fields


class GlossaryTermSerializer(serializers.ModelSerializer):
    class Meta:
        model = GlossaryTerm
        fields = (
            "id",
            "term",
            "definition",
            "source",
            "category",
            "entry_type",
            "tags",
        )
        read_only_fields = fields