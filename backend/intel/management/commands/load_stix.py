import json
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from intel.models import StixObject


BUNDLES = (
    ("enterprise-attack", Path("/data/stix_bundles/enterprise-attack.json")),
    ("capec", Path("/data/stix_bundles/capec.json")),
)


class Command(BaseCommand):
    help = "Import MITRE ATT&CK and CAPEC STIX bundles."

    def handle(self, *args, **options):
        for source, path in BUNDLES:
            try:
                with path.open(encoding="utf-8") as bundle_file:
                    bundle = json.load(bundle_file)
            except (OSError, json.JSONDecodeError) as exc:
                raise CommandError(f"Could not read {path}: {exc}") from exc

            if not isinstance(bundle, dict) or not isinstance(bundle.get("objects"), list):
                raise CommandError(f"{path} is not a valid STIX bundle.")

            rows = []
            for index, obj in enumerate(bundle["objects"], start=1):
                if (
                    not isinstance(obj, dict)
                    or not isinstance(obj.get("id"), str)
                    or not isinstance(obj.get("type"), str)
                ):
                    raise CommandError(f"Invalid STIX object #{index} in {path}.")

                rows.append(
                    StixObject(
                        source=source,
                        stix_id=obj["id"],
                        object_type=obj["type"],
                        name=obj.get("name") if isinstance(obj.get("name"), str) else "",
                        description=(
                            obj.get("description")
                            if isinstance(obj.get("description"), str)
                            else ""
                        ),
                        data=obj,
                    )
                )

            with transaction.atomic():
                for start in range(0, len(rows), 500):
                    StixObject.objects.bulk_create(
                        rows[start : start + 500],
                        batch_size=500,
                        update_conflicts=True,
                        unique_fields=["source", "stix_id"],
                        update_fields=["object_type", "name", "description", "data"],
                    )

            self.stdout.write(
                self.style.SUCCESS(f"Imported {len(rows)} objects from {path.name}.")
            )