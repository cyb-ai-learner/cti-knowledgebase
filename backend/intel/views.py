from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import render
from django.shortcuts import get_object_or_404, render

from .models import GlossaryTerm, StixObject


def dashboard(request):
    counts = {
        row["source"]: row["total"]
        for row in StixObject.objects.values("source").annotate(total=Count("id"))
    }
    return render(
        request,
        "intel/dashboard.html",
        {
            "attack_count": counts.get("enterprise-attack", 0),
            "capec_count": counts.get("capec", 0),
            "glossary_count": GlossaryTerm.objects.count(),
        },
    )


def _attack_pattern_list(request, source, template_name):
    objects = StixObject.objects.filter(
        source=source,
        object_type="attack-pattern",
    ).order_by("name")

    page_obj = Paginator(objects, 50).get_page(request.GET.get("page"))
    return render(request, template_name, {"page_obj": page_obj})


def attack_list(request):
    return _attack_pattern_list(
        request, "enterprise-attack", "intel/attack_list.html"
    )


def capec_list(request):
    return _attack_pattern_list(request, "capec", "intel/capec_list.html")


def glossary_list(request):
    query = request.GET.get("q", "").strip()
    terms = GlossaryTerm.objects.all().order_by("term", "category")

    if query:
        terms = terms.filter(
            Q(term__icontains=query)
            | Q(definition__icontains=query)
            | Q(category__icontains=query)
        )

    page_obj = Paginator(terms, 50).get_page(request.GET.get("page"))
    return render(
        request,
        "intel/glossary.html",
        {"page_obj": page_obj, "query": query},
    )


def attack_matrix(request):
    matrix_object = StixObject.objects.filter(
        source="enterprise-attack",
        object_type="x-mitre-matrix",
    ).first()

    if matrix_object is None:
        return render(request, "intel/attack_matrix.html", {"tactics": []})

    tactic_objects = {
        tactic.stix_id: tactic
        for tactic in StixObject.objects.filter(
            source="enterprise-attack",
            object_type="x-mitre-tactic",
        )
    }
    techniques_by_tactic = {
        tactic.data.get("x_mitre_shortname"): []
        for tactic in tactic_objects.values()
        if tactic.data.get("x_mitre_shortname")
    }

    techniques = StixObject.objects.filter(
        source="enterprise-attack",
        object_type="attack-pattern",
    ).only("stix_id", "name", "data")

    for technique in techniques.iterator():
        data = technique.data
        if data.get("revoked") or data.get("x_mitre_deprecated"):
            continue

        attack_id = ""
        for reference in data.get("external_references", []):
            if (
                isinstance(reference, dict)
                and reference.get("source_name") == "mitre-attack"
                and isinstance(reference.get("external_id"), str)
            ):
                attack_id = reference["external_id"]
                break

        for phase in data.get("kill_chain_phases", []):
            if not isinstance(phase, dict) or phase.get("kill_chain_name") != "mitre-attack":
                continue

            tactic_techniques = techniques_by_tactic.get(phase.get("phase_name"))
            if tactic_techniques is not None:
                tactic_techniques.append(
                    {
                        "name": technique.name or technique.stix_id,
                        "attack_id": attack_id,
                        "url": (
                            "https://attack.mitre.org/techniques/"
                            f"{attack_id.replace('.', '/')}/"
                            if attack_id
                            else ""
                        ),
                        "is_subtechnique": bool(
                            data.get("x_mitre_is_subtechnique", False)
                        ),
                        "id": technique.pk,
                    }
                )

    tactics = []
    for tactic_id in matrix_object.data.get("tactic_refs", []):
        tactic = tactic_objects.get(tactic_id)
        if tactic is None:
            continue

        shortname = tactic.data.get("x_mitre_shortname", "")
        tactic_techniques = techniques_by_tactic.get(shortname, [])
        tactics.append(
            {
                "name": tactic.name,
                "techniques": sorted(
                    tactic_techniques,
                    key=lambda item: (item["name"].casefold(), item["attack_id"]),
                ),
            }
        )

    return render(request, "intel/attack_matrix.html", {"tactics": tactics})


def attack_detail(request, pk):
    item = get_object_or_404(
        StixObject,
        pk=pk,
        source="enterprise-attack",
        object_type="attack-pattern",
    )
    data = item.data

    attack_id = ""
    for reference in data.get("external_references", []):
        if (
            isinstance(reference, dict)
            and reference.get("source_name") == "mitre-attack"
            and isinstance(reference.get("external_id"), str)
        ):
            attack_id = reference["external_id"]
            break

    tactics = [
        phase["phase_name"]
        for phase in data.get("kill_chain_phases", [])
        if isinstance(phase, dict) and phase.get("kill_chain_name") == "mitre-attack"
    ]

    return render(
        request,
        "intel/attack_detail.html",
        {
            "item": item,
            "attack_id": attack_id,
            "platforms": data.get("x_mitre_platforms", []),
            "tactics": tactics,
        },
    )


def capec_detail(request, pk):
    item = get_object_or_404(
        StixObject,
        pk=pk,
        source="capec",
        object_type="attack-pattern",
    )
    capec_url = next(
        (
            reference["url"]
            for reference in item.data.get("external_references", [])
            if isinstance(reference, dict)
            and reference.get("source_name") == "capec"
            and isinstance(reference.get("url"), str)
            and reference["url"].startswith("https://capec.mitre.org/")
        ),
        "",
    )
    return render(
        request,
        "intel/capec_detail.html",
        {"item": item, "capec_url": capec_url},
    )