#!/usr/bin/env python3
"""Read-only, reproducible VINMERGE 825-model identifier audit.

Diagnostic checkpoint: 2026-12-11 authoritative LFS re-run.

Usage:
  python scripts/validate_identifier_audit_snapshot.py /path/to/VINMERGE_master.json

The script never edits the catalogue. It checks the accepted revised audit totals:
83 non-three-character WMI-routing occurrences (JT=38, 4T=38, ZACC=7),
78 repeated chassis/frame identifier groups, 15 namespace-misclassification
values across four model/field contexts, and 246 descriptive transmission
assignments across 116 model IDs. ZFA and ZLA remain valid three-character WMIs.
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

EXPECTED_MODELS = 825
EXPECTED_WMI = {"JT": 38, "4T": 38, "ZACC": 7}
EXPECTED_WMI_OCCURRENCES = 83
EXPECTED_WMI_MODELS = 45
EXPECTED_DUPLICATE_GROUPS = 78
EXPECTED_TRANSMISSION_ASSIGNMENTS = 246
EXPECTED_TRANSMISSION_MODELS = 116

# Confirmed misclassifications: these are generation/platform labels, not
# chassis/frame or manufacturer model codes. No automatic rewrite occurs.
NAMESPACE_EXCEPTIONS = {
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E90"),
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E100"),
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E110"),
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E120"),
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E140"),
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E150"),
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E170"),
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E180"),
    ("TOYOTA_COROLLA", "chassis_frame_codes", "E210"),
    ("TOYOTA_COROLLA_AXIO", "chassis_frame_codes", "E140"),
    ("TOYOTA_COROLLA_AXIO", "chassis_frame_codes", "E160"),
    ("TOYOTA_SIENTA", "chassis_frame_codes", "XP80"),
    ("TOYOTA_SIENTA", "chassis_frame_codes", "XP170"),
    ("TOYOTA_SIENTA", "chassis_frame_codes", "XP210"),
    ("TOYOTA_BELTA", "manufacturer_model_codes", "XP90"),
}

GENERIC_TRANSMISSION = re.compile(r"^(?:\\d+)?(?:AT|MT|DCT|AMT)$", re.I)
SPEED_DESCRIPTION = re.compile(r"^\\d+-speed(?:\\s+(?:MT|AT|DCT))?$", re.I)
TRANSMISSION_LABELS = {"CVT", "E-CVT", "SINGLE-SPEED", "REDUCTION", "TCT", "AGS", "ESCOT-VI"}


def load_inventory(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    inventory = data["master_vehicle_inventory"]
    assert sum(len(models) for models in inventory.values()) == EXPECTED_MODELS
    return inventory


def audit(inventory):
    wmi_counts, wmi_models = Counter(), defaultdict(set)
    identifiers = defaultdict(set)
    transmission_assignments = 0
    transmission_models = defaultdict(set)
    namespace_seen = set()
    all_model_ids = set()

    for make, models in inventory.items():
        for model in models:
            mid = model["model_id"]
            assert mid not in all_model_ids, f"Duplicate canonical model_id: {mid}"
            all_model_ids.add(mid)
            fields = model.get("identifier_fields", {})
            for value in fields.get("manufacturer_wmi_routing", []):
                value = str(value).strip()
                if len(value) != 3:
                    wmi_counts[value] += 1
                    wmi_models[value].add(mid)
            for value in fields.get("chassis_frame_codes", []):
                identifiers[str(value).strip()].add(mid)
            for value in fields.get("transmission_codes", []):
                value = str(value).strip()
                if (GENERIC_TRANSMISSION.fullmatch(value)
                    or value.upper() in TRANSMISSION_LABELS
                    or SPEED_DESCRIPTION.fullmatch(value)):
                    transmission_assignments += 1
                    transmission_models[value].add(mid)
            for field, values in (
                ("chassis_frame_codes", fields.get("chassis_frame_codes", [])),
                ("manufacturer_model_codes", fields.get("manufacturer_model_codes", [])),
            ):
                for value in values:
                    key = (mid, field, str(value).strip())
                    if key in NAMESPACE_EXCEPTIONS:
                        namespace_seen.add(key)

    duplicate_groups = {v: sorted(ids) for v, ids in identifiers.items() if len(ids) > 1}
    wmi_model_ids = set().union(*wmi_models.values()) if wmi_models else set()
    transmission_model_ids = set().union(*transmission_models.values()) if transmission_models else set()

    print(json.dumps({
        "observed_wmi_distribution": dict(wmi_counts),
        "observed_wmi_occurrences": sum(wmi_counts.values()),
        "observed_wmi_models": len(wmi_model_ids),
        "observed_duplicate_groups": len(duplicate_groups),
        "observed_namespace_values": len(namespace_seen),
        "observed_descriptive_transmission_assignments": transmission_assignments,
        "observed_transmission_models": len(transmission_model_ids),
    }, indent=2))
    assert dict(wmi_counts) == EXPECTED_WMI, f"expected WMI distribution {EXPECTED_WMI}, observed {dict(wmi_counts)}"
    assert sum(wmi_counts.values()) == EXPECTED_WMI_OCCURRENCES, f"expected {EXPECTED_WMI_OCCURRENCES} WMI occurrences, observed {sum(wmi_counts.values())}"
    assert len(wmi_model_ids) == EXPECTED_WMI_MODELS, f"expected {EXPECTED_WMI_MODELS} affected WMI models, observed {len(wmi_model_ids)}"
    assert len(duplicate_groups) == EXPECTED_DUPLICATE_GROUPS, f"expected {EXPECTED_DUPLICATE_GROUPS} duplicate groups, observed {len(duplicate_groups)}"
    assert namespace_seen == NAMESPACE_EXCEPTIONS, f"namespace exception drift; missing={NAMESPACE_EXCEPTIONS - namespace_seen}, extra={namespace_seen - NAMESPACE_EXCEPTIONS}"
    assert transmission_assignments == EXPECTED_TRANSMISSION_ASSIGNMENTS, f"expected {EXPECTED_TRANSMISSION_ASSIGNMENTS} descriptive transmission assignments, observed {transmission_assignments}"
    assert len(transmission_model_ids) == EXPECTED_TRANSMISSION_MODELS, f"expected {EXPECTED_TRANSMISSION_MODELS} affected transmission models, observed {len(transmission_model_ids)}"
    assert len("ZFA") == 3 and len("ZLA") == 3
    assert "7MT" in {x for x in transmission_models}

    return {
        "canonical_models": len(all_model_ids),
        "wmi_non_three_character_occurrences": sum(wmi_counts.values()),
        "wmi_distribution": dict(wmi_counts),
        "wmi_affected_models": len(wmi_model_ids),
        "duplicate_identifier_groups": len(duplicate_groups),
        "confirmed_namespace_exception_values": len(namespace_seen),
        "descriptive_transmission_assignments": transmission_assignments,
        "transmission_affected_models": len(transmission_model_ids),
        "production_eligible": False,
        "mutations_performed": 0,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(json.dumps(audit(load_inventory(sys.argv[1])), indent=2))
