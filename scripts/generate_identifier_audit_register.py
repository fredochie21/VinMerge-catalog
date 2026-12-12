#!/usr/bin/env python3
"""Generate exact, read-only identifier exception rows from the supplied 825-model snapshot.

Source references are never invented. Missing case-level provenance remains an explicit
release blocker even when the structural exception register validates.
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

EXPECTED = {"canonical_models": 825, "wmi_exceptions": 83,
            "duplicate_identifier_groups": 78, "namespace_misclassifications": 15,
            "descriptive_transmission_assignments": 246}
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
GENERIC = re.compile(r"^(?:\d+)?(?:AT|MT|DCT|AMT)$", re.I)
SPEED = re.compile(r"^\d+-speed(?:\s+(?:MT|AT|DCT))?$", re.I)
LABELS = {"CVT", "E-CVT", "SINGLE-SPEED", "REDUCTION", "TCT", "AGS", "ESCOT-VI"}

def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: generate_identifier_audit_register.py SNAPSHOT.json OUTPUT.json")
    snapshot, output = map(Path, sys.argv[1:])
    data = json.loads(snapshot.read_text(encoding="utf-8"))
    models = {r["model_id"]: r for rows in data["master_vehicle_inventory"].values() for r in rows}
    wmi, transmission = [], []
    duplicates = defaultdict(set)
    for mid, rec in models.items():
        fields = rec.get("identifier_fields", {})
        for value in fields.get("manufacturer_wmi_routing", []):
            value = str(value).strip()
            if len(value) != 3:
                wmi.append({"canonical_model_id": mid, "value": value,
                            "field_path": "identifier_fields.manufacturer_wmi_routing",
                            "source_ref": None, "provenance_status": "SOURCE_REFERENCE_REQUIRED"})
        for value in fields.get("chassis_frame_codes", []):
            duplicates[str(value).strip()].add(mid)
        for value in fields.get("transmission_codes", []):
            value = str(value).strip()
            if GENERIC.fullmatch(value) or value.upper() in LABELS or SPEED.fullmatch(value):
                transmission.append({"canonical_model_id": mid, "value": value,
                                     "field_path": "identifier_fields.transmission_codes",
                                     "classification": "descriptive", "source_ref": None,
                                     "provenance_status": "SOURCE_REFERENCE_REQUIRED"})
    duplicate_rows = [{"namespace": "chassis_frame_codes", "identifier": value,
                       "canonical_model_ids": sorted(ids), "source_refs": [],
                       "provenance_status": "SOURCE_REFERENCE_REQUIRED"}
                      for value, ids in sorted(duplicates.items()) if len(ids) > 1]
    namespace_rows = []
    for mid, field, value in sorted(NAMESPACE_EXCEPTIONS):
        namespace_rows.append({"canonical_model_id": mid,
            "current_field_path": f"identifier_fields.{field}", "value": value,
            "expected_field_path": None,
            "classification": "CONFIRMED_NAMESPACE_MISCLASSIFICATION_TARGET_REVIEW_REQUIRED",
            "source_ref": None, "provenance_status": "SOURCE_REFERENCE_REQUIRED"})
    observed = {"canonical_models": len(models), "wmi_exceptions": len(wmi),
                "duplicate_identifier_groups": len(duplicate_rows),
                "namespace_misclassifications": len(namespace_rows),
                "descriptive_transmission_assignments": len(transmission)}
    if observed != EXPECTED:
        raise SystemExit(f"FAIL: observed counts differ from accepted checkpoint: {observed}")
    result = {
        "schema_version": "1.0.0",
        "checkpoint": "VINMERGE_IDENTIFIER_AUDIT_2026-12-11",
        "status": "RESEARCH_CASE_ROWS_COMPLETE_PROVENANCE_INCOMPLETE",
        "production_eligible": False,
        "snapshot": {"path": str(snapshot), "sha256": __import__("hashlib").sha256(snapshot.read_bytes()).hexdigest()},
        "expected_counts": EXPECTED, "observed_counts": observed,
        "wmi_exceptions": sorted(wmi, key=lambda x: (x["canonical_model_id"], x["value"])),
        "duplicate_identifier_groups": duplicate_rows,
        "namespace_misclassifications": namespace_rows,
        "descriptive_transmission_assignments": sorted(transmission, key=lambda x: (x["canonical_model_id"], x["value"])),
        "provenance_policy": "No case-level source references are fabricated. source_ref remains null pending recovery of supporting evidence. This research register is not production approval.",
        "safeguards": {"catalogue_mutations": 0, "identifier_normalization_performed": False,
                       "fitment_created": False, "production_promotion": False}
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "observed_counts": observed,
                      "output": str(output), "production_eligible": False}, indent=2))

if __name__ == "__main__":
    main()
