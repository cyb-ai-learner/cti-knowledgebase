import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from intel.models import GlossaryTerm


class Command(BaseCommand):
    help = "Import glossary terms from JSON files in /data/glossary."

    def handle(self, *args, **options):
        data_dir = Path("/data/glossary")
        files = sorted(data_dir.glob("*.json"))

        if not files:
            raise CommandError(f"No glossary JSON files found in {data_dir}.")

        total = 0

        for path in files:
            try:
                with path.open(encoding="utf-8") as glossary_file:
                    entries = json.load(glossary_file)
            except (OSError, json.JSONDecodeError) as exc:
                raise CommandError(f"Could not read {path}: {exc}") from exc

            if not isinstance(entries, list):
                raise CommandError(f"{path} must contain a JSON list.")

            rows = []
            seen_entries = {}

            for index, entry in enumerate(entries, start=1):
                if not isinstance(entry, dict):
                    raise CommandError(f"Entry #{index} in {path} must be an object.")

                term = entry.get("name") or entry.get("term")
                definition = entry.get("description") or entry.get("definition")
                source = entry.get("source", "")
                category = entry.get("category", "")
                entry_type = entry.get("type", "")
                tags = entry.get("tags", [])

                if not isinstance(term, str) or not term.strip():
                    raise CommandError(f"Entry #{index} in {path} needs a non-empty term.")
                if not isinstance(definition, str) or not definition.strip():
                    raise CommandError(
                        f"Entry #{index} in {path} needs a non-empty definition."
                    )
                if not isinstance(source, str):
                    raise CommandError(f"Entry #{index} in {path} has an invalid source.")
                if not isinstance(category, str):
                    raise CommandError(f"Entry #{index} in {path} has an invalid category.")
                if not isinstance(entry_type, str):
                    raise CommandError(f"Entry #{index} in {path} has an invalid type.")
                if not isinstance(tags, list) or not all(
                    isinstance(tag, str) for tag in tags
                ):
                    raise CommandError(f"Entry #{index} in {path} has invalid tags.")

                term = term.strip()
                definition = definition.strip()
                source = source.strip()
                category = category.strip()
                entry_type = entry_type.strip()
                tags = [tag.strip() for tag in tags if tag.strip()]
                key = (term, category)
                signature = (definition, source, entry_type, tuple(tags))

                if key in seen_entries:
                    if seen_entries[key] != signature:
                        raise CommandError(
                            f"Conflicting duplicate term {term!r} in category "
                            f"{category!r} in {path}."
                        )
                    continue
                seen_entries[key] = signature

                rows.append(
                    GlossaryTerm(
                        term=term,
                        definition=definition,
                        source=source,
                        category=category,
                        entry_type=entry_type,
                        tags=tags,
                    )
                )

            with transaction.atomic():
                for start in range(0, len(rows), 500):
                    GlossaryTerm.objects.bulk_create(
                        rows[start : start + 500],
                        batch_size=500,
                        update_conflicts=True,
                        unique_fields=["term", "category"],
                        update_fields=[
                            "definition",
                            "source",
                            "category",
                            "entry_type",
                            "tags",
                        ],
                    )

            total += len(rows)
            self.stdout.write(
                self.style.SUCCESS(f"Imported {len(rows)} terms from {path.name}.")
            )

        self.stdout.write(self.style.SUCCESS(f"Total glossary terms imported: {total}."))