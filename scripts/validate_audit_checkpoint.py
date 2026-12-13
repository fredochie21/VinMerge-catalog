#!/usr/bin/env python3
"""Read-only, reproducible validation for the revised VINMERGE identifier audit.

Usage:
  python scripts/validate_audit_checkpoint.py \
    --catalog <corrected-825-model-identifier-snapshot.json> \
    --checkpoint enrichment/research/audit-case-register-2026-12-11.json

Use the corrected audit snapshot, not a superseded Phase 1 identifier snapshot.
The checkpoint register must contain the exact revised case rows. This script fails
closed while the register is only a template. It never rewrites catalogue records.
"""
from __future__ import annotations
import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

WMI_FIELD = "manufacturer_wmi_routing"

EXPECTED = {
    "canonical_models": 825,
    "wmi_exceptions": 83,
    "duplicate_identifier_groups": 78,
    "descriptive_transmission_assignments": 246,
}
ACCEPTED_VALID_WMI = {"ZFA", "ZLA"}
FIELD_MAP = {
    "wmi": WMI_FIELD,
    "chassis_frame_codes": "chassis_frame_codes",
    "manufacturer_model_codes": "manufacturer_model_codes",
    "engine_codes": "engine_codes",
    "transmission_codes": "transmission_codes",
}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def extract_records(catalog: dict) -> list[dict]:
    """Flatten the accepted 825-master schema without changing record content."""
    inventory = catalog.get("master_vehicle_inventory")
    if not isinstance(inventory, dict):
        raise SystemExit("FAIL: catalog must contain master_vehicle_inventory")
    return [record for batch_records in inventory.values() for record in batch_records]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, required=True)
    ap.add_argument("--checkpoint", type=Path, required=True)
    args = ap.parse_args()

    catalog = load(args.catalog)
    checkpoint = load(args.checkpoint)
    records = extract_records(catalog)
    if len(records) != EXPECTED["canonical_models"]:
        raise SystemExit(f"FAIL: catalogue slice count {len(records)} != 825")
    by_id = {r["model_id"]: r for r in records}
    if len(by_id) != 825:
        raise SystemExit("FAIL: canonical model IDs are not unique")

    expected = checkpoint.get("expected_counts", {})
    for key, value in EXPECTED.items():
        if expected.get(key) != value:
            raise SystemExit(f"FAIL: expected_counts.{key} must be {value}")

    wmi_rows = checkpoint.get("wmi_exceptions", [])
    duplicate_rows = checkpoint.get("duplicate_identifier_groups", [])
    namespace_rows = checkpoint.get("namespace_misclassifications", [])
    transmission_rows = checkpoint.get("descriptive_transmission_assignments", [])
    descriptive_values = set(checkpoint.get("descriptive_transmission_values", []))

    if len(wmi_rows) != EXPECTED["wmi_exceptions"]:
        raise SystemExit(f"FAIL: WMI exception register has {len(wmi_rows)} rows, expected 83")
    if len(duplicate_rows) != EXPECTED["duplicate_identifier_groups"]:
        raise SystemExit(f"FAIL: duplicate register has {len(duplicate_rows)} groups, expected 78")
    if len(transmission_rows) != EXPECTED["descriptive_transmission_assignments"]:
        raise SystemExit(f"FAIL: descriptive transmission register has {len(transmission_rows)} rows, expected 246")
    if not namespace_rows or expected.get("namespace_misclassifications") != len(namespace_rows):
        raise SystemExit("FAIL: namespace misclassification count is missing or differs from register")
    if not descriptive_values:
        raise SystemExit("FAIL: descriptive_transmission_values must be populated from the revised checkpoint")

    errors = []
    wmi_keys = set()
    for item in wmi_rows:
        mid, value = item.get("canonical_model_id"), item.get("value")
        key = (mid, value)
        if mid not in by_id or not isinstance(value, str):
            errors.append(f"WMI: invalid model/value {mid!r}/{value!r}")
            continue
        if key in wmi_keys:
            errors.append(f"WMI: duplicate exception row {key}")
        wmi_keys.add(key)
        if value not in by_id[mid].get("identifier_fields", {}).get(WMI_FIELD, []):
            errors.append(f"WMI: {mid} does not contain {value!r} at identifier_fields.manufacturer_wmi_routing")
        exception_type = item.get("exception_type")
        if exception_type not in {"length", "manufacturer_assignment", "namespace", "market_scope", "other"}:
            errors.append(f"WMI: {mid}/{value} has invalid or missing exception_type")
        if value in ACCEPTED_VALID_WMI:
            errors.append(f"WMI: accepted valid WMI {value} incorrectly listed as exception")
        if exception_type == "length" and len(value) == 3 and re.fullmatch(r"[A-Z0-9]{3}", value):
            errors.append(f"WMI: {mid}/{value} is three characters and cannot be a length exception")
        if not item.get("reason") or not item.get("source_ref"):
            errors.append(f"WMI: {mid}/{value} lacks reason/source_ref")

    # Every non-three-character WMI occurrence must be accounted for in the revised register.
    for rec in records:
        for value in rec.get("identifier_fields", {}).get(WMI_FIELD, []):
            if len(value) != 3 and (rec["model_id"], value) not in wmi_keys:
                errors.append(f"WMI: unregistered non-three-character value {rec['model_id']}/{value}")

    duplicate_namespaces = checkpoint.get("duplicate_identifier_namespaces", ["chassis_frame_codes"])
    if not duplicate_namespaces or any(ns not in FIELD_MAP for ns in duplicate_namespaces):
        raise SystemExit("FAIL: duplicate_identifier_namespaces must list valid identifier namespaces")
    computed_groups = defaultdict(set)
    for rec in records:
        fields = rec.get("identifier_fields", {})
        for namespace in duplicate_namespaces:
            field_name = FIELD_MAP[namespace]
            for value in fields.get(field_name, []):
                computed_groups[(namespace, value)].add(rec["model_id"])
    computed_groups = {k: v for k, v in computed_groups.items() if len(v) > 1}

    listed_groups = {}
    for group in duplicate_rows:
        ns, value = group.get("namespace"), group.get("identifier")
        mids = group.get("canonical_model_ids", [])
        key = (ns, value)
        if ns not in FIELD_MAP or not value or len(mids) < 2 or len(mids) != len(set(mids)):
            errors.append(f"Duplicate group malformed: {group!r}")
            continue
        if key in listed_groups:
            errors.append(f"Duplicate group repeated: {key}")
        listed_groups[key] = set(mids)
        for mid in mids:
            if mid not in by_id or value not in by_id[mid].get("identifier_fields", {}).get(FIELD_MAP[ns], []):
                errors.append(f"Duplicate group {key}: {mid} does not contain value in namespace")
    if listed_groups != computed_groups:
        missing = sorted(set(computed_groups) - set(listed_groups))
        extra = sorted(set(listed_groups) - set(computed_groups))
        errors.append(f"Duplicate groups are not exhaustive; missing={missing[:20]}, extra={extra[:20]}")

    for item in namespace_rows:
        mid = item.get("canonical_model_id")
        wrong = item.get("current_field_path")
        correct = item.get("expected_field_path")
        value = item.get("value")
        if mid not in by_id or not wrong or not correct or not value or wrong == correct:
            errors.append(f"Namespace case malformed: {item!r}")
            continue
        if not item.get("reason") or not item.get("source_ref"):
            errors.append(f"Namespace case {mid}/{value}: missing reason/source_ref")
        wrong_key = wrong.rsplit(".", 1)[-1]
        if value not in by_id[mid].get("identifier_fields", {}).get(wrong_key, []):
            errors.append(f"Namespace case {mid}/{value}: not found at {wrong}")

    computed_transmissions = []
    for rec in records:
        for value in rec.get("identifier_fields", {}).get("transmission_codes", []):
            if value in descriptive_values:
                computed_transmissions.append((rec["model_id"], value))
    listed_transmissions = []
    for item in transmission_rows:
        mid, value = item.get("canonical_model_id"), item.get("value")
        if mid not in by_id or not isinstance(value, str):
            errors.append(f"Transmission case malformed: {item!r}")
            continue
        if value not in by_id[mid].get("identifier_fields", {}).get("transmission_codes", []):
            errors.append(f"Transmission case {mid}/{value}: absent from transmission_codes")
        if item.get("classification") != "descriptive":
            errors.append(f"Transmission case {mid}/{value}: classification must be descriptive")
        if not item.get("reason") or not item.get("source_ref"):
            errors.append(f"Transmission case {mid}/{value}: missing reason/source_ref")
        listed_transmissions.append((mid, value))
    if len(computed_transmissions) != EXPECTED["descriptive_transmission_assignments"]:
        errors.append(f"Catalogue has {len(computed_transmissions)} descriptive transmission assignments, expected 246")
    if sorted(listed_transmissions) != sorted(computed_transmissions):
        errors.append("Descriptive transmission register is not exhaustive or has duplicate/missing assignments")

    if errors:
        print(f"FAIL: {len(errors)} audit validation error(s)")
        for error in errors[:100]:
            print(" - " + error)
        return 1
    print("PASS: 825 canonical models; 83 WMI exceptions; 78 exhaustive duplicate groups; "
          f"{len(namespace_rows)} namespace cases; 246 exhaustive descriptive transmission assignments.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
