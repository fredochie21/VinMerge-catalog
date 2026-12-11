#!/usr/bin/env python3
"""Reproducible read-only checks for the 2026-12-11 VINMERGE identifier audit.

The corrected case register is intentionally a separate input. Do not regenerate it
from superseded findings or silently rewrite source identifiers.

Usage:
  python scripts/validate_audit_checkpoint.py \
    --catalog enrichment/phase1/VINMERGE_825_IDENTIFIER_SLICES_2026-09-19.json \
    --checkpoint enrichment/research/audit-case-register-2026-12-11.json

The checkpoint register must contain the corrected, exact affected IDs, paths and
values. The template is deliberately incomplete until those case records are supplied.
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

EXPECTED = {
    "wmi_exceptions": 83,
    "duplicate_identifier_groups": 78,
    "descriptive_transmission_assignments": 246,
}
ALLOWED_VALID_WMI = {"ZFA", "ZLA"}
FIELD_MAP = {
    "wmi": "wmi",
    "chassis_frame_codes": "chassis_frame_codes",
    "manufacturer_model_codes": "manufacturer_model_codes",
    "engine_codes": "engine_codes",
    "transmission_codes": "transmission_codes",
}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", type=Path, required=True)
    ap.add_argument("--checkpoint", type=Path, required=True)
    args = ap.parse_args()
    catalog = load(args.catalog)
    checkpoint = load(args.checkpoint)

    records = catalog.get("slices", [])
    if len(records) != 825:
        raise SystemExit(f"FAIL: catalogue slice count {len(records)} != 825")
    by_id = {r["model_id"]: r for r in records}
    if len(by_id) != 825:
        raise SystemExit("FAIL: canonical model IDs are not unique")

    expected = checkpoint.get("expected_counts", {})
    for key, value in EXPECTED.items():
        if expected.get(key) != value:
            raise SystemExit(f"FAIL: expected_counts.{key} must be {value}")

    wmi = checkpoint.get("wmi_exceptions", [])
    duplicates = checkpoint.get("duplicate_identifier_groups", [])
    namespaces = checkpoint.get("namespace_misclassifications", [])
    transmissions = checkpoint.get("descriptive_transmission_assignments", [])

    if len(wmi) != EXPECTED["wmi_exceptions"]:
        raise SystemExit(f"FAIL: WMI exception register has {len(wmi)} rows, expected 83")
    if len(duplicates) != EXPECTED["duplicate_identifier_groups"]:
        raise SystemExit(f"FAIL: duplicate register has {len(duplicates)} groups, expected 78")
    if len(transmissions) != EXPECTED["descriptive_transmission_assignments"]:
        raise SystemExit(f"FAIL: descriptive transmission register has {len(transmissions)} rows, expected 246")
    if not namespaces:
        raise SystemExit("FAIL: confirmed namespace misclassifications register is empty")
    if expected.get("namespace_misclassifications") != len(namespaces):
        raise SystemExit("FAIL: namespace misclassification count does not match register")

    errors = []
    for item in wmi:
        mid, value = item.get("canonical_model_id"), item.get("value")
        if mid not in by_id or not isinstance(value, str):
            errors.append(f"WMI: invalid model/value {mid!r}/{value!r}")
            continue
        actual = by_id[mid].get("identifier_fields", {}).get("wmi", [])
        if value not in actual:
            errors.append(f"WMI: {mid} does not contain {value!r} at identifier_fields.wmi")
        exception_type = item.get("exception_type")
        if value in ALLOWED_VALID_WMI:
            errors.append(f"WMI: accepted valid WMI {value} incorrectly listed as exception")
        if exception_type not in {"length", "manufacturer_assignment", "namespace", "market_scope", "other"}:
            errors.append(f"WMI: {mid}/{value} has invalid or missing exception_type")
        if exception_type == "length" and len(value) == 3 and re.fullmatch(r"[A-Z0-9]{3}", value):
            errors.append(f"WMI: {mid}/{value} is three characters and cannot be a length exception")
        if not item.get("reason") or not item.get("source_ref"):
            errors.append(f"WMI: {mid}/{value} lacks reason/source_ref")

    seen_groups = set()
    for group in duplicates:
        ns = group.get("namespace")
        value = group.get("identifier")
        mids = group.get("canonical_model_ids", [])
        if ns not in FIELD_MAP or not value or len(mids) < 2 or len(mids) != len(set(mids)):
            errors.append(f"Duplicate group malformed: {group!r}")
            continue
        key = (ns, value)
        if key in seen_groups:
            errors.append(f"Duplicate group repeated: {key}")
        seen_groups.add(key)
        actual_members = {
            rec["model_id"] for rec in records
            if value in rec.get("identifier_fields", {}).get(FIELD_MAP[ns], [])
        }
        if set(mids) != actual_members:
            errors.append(f"Duplicate group {key}: listed membership differs from catalogue membership")
        for mid in mids:
            if mid not in by_id or value not in by_id[mid].get("identifier_fields", {}).get(FIELD_MAP[ns], []):
                errors.append(f"Duplicate group {key}: {mid} does not contain value in namespace")

    for item in namespaces:
        mid = item.get("canonical_model_id")
        wrong = item.get("current_field_path")
        correct = item.get("expected_field_path")
        value = item.get("value")
        if mid not in by_id or not wrong or not correct or not value:
            errors.append(f"Namespace case malformed: {item!r}")
            continue
        if not item.get("reason") or not item.get("source_ref"):
            errors.append(f"Namespace case {mid}/{value}: missing reason/source_ref")
        # Confirm the source value is actually present in the field identified as wrong.
        wrong_key = wrong.rsplit(".", 1)[-1]
        if value not in by_id[mid].get("identifier_fields", {}).get(wrong_key, []):
            errors.append(f"Namespace case {mid}/{value}: not found at {wrong}")

    for item in transmissions:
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

    if errors:
        print(f"FAIL: {len(errors)} audit validation error(s)")
        for error in errors[:100]:
            print(" - " + error)
        return 1
    print("PASS: 825 canonical models; 83 WMI exceptions; 78 duplicate groups; "
          f"{len(namespaces)} namespace cases; 246 descriptive transmission assignments.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
