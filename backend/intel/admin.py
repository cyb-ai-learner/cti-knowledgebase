from django.contrib import admin

from .models import GlossaryTerm, StixObject


@admin.register(StixObject)
class StixObjectAdmin(admin.ModelAdmin):
    list_display = ("name", "source", "object_type", "stix_id")
    list_filter = ("source", "object_type")
    search_fields = ("name", "stix_id", "description")
    ordering = ("source", "object_type", "name")
    list_per_page = 50
    readonly_fields = (
        "source",
        "stix_id",
        "object_type",
        "name",
        "description",
        "data",
    )


@admin.register(GlossaryTerm)
class GlossaryTermAdmin(admin.ModelAdmin):
    list_display = ("term", "category", "entry_type", "source")
    list_filter = ("category", "entry_type", "source")
    search_fields = ("term", "definition")
    ordering = ("term", "category")