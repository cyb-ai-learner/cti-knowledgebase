from django.db import models


class StixObject(models.Model):
    source = models.CharField(max_length=32)
    stix_id = models.CharField(max_length=255)
    object_type = models.CharField(max_length=100)
    name = models.CharField(max_length=500, blank=True)
    description = models.TextField(blank=True)
    data = models.JSONField(default=dict)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("source", "stix_id"),
                name="unique_stix_source_id",
            ),
        ]

    def __str__(self):
        return self.name or self.stix_id


class GlossaryTerm(models.Model):
    term = models.CharField(max_length=255)
    definition = models.TextField()
    source = models.CharField(max_length=255, blank=True)
    category = models.CharField(max_length=100, blank=True)
    entry_type = models.CharField(max_length=50, blank=True)
    tags = models.JSONField(default=list, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("term", "category"),
                name="unique_glossary_term_category",
            ),
        ]

    def __str__(self):
        return self.term