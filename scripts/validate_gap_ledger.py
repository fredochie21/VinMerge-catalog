"""
validate_gap_ledger.py
======================
Validate the generated gap ledger for completeness, duplicate IDs and evidence integrity.

Usage:
    python scripts/validate_gap_ledger.py --ledger orchestration/ledger/gap_ledger.json
"""
from __future__ import annotations
import json, sys
from pathlib import Path

REQUIRED_SLICES = [
    "vin_identity", "model_variant_identity", "oem_parts_context",
    "vin_history_context", "aliases_cross_reference", "regional_relevance",
    "provenance_confidence", "specs_configuration", "maintenance_regional",
    "fluids_engine_trans", "fluids_coolant", "battery_spec",
    "tyres_wheels", "imagery_rights_cleared",
]
VALID_STATUSES = {"gap", "in_progress", "evidence_pending_review", "verified", "not_applicable"}

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", default="orchestration/ledger/gap_ledger.json")
    args = parser.parse_args()

    path = Path(args.ledger)
    if not path.exists():
        print(f"ERROR: ledger not found at {path}", file=sys.stderr)
        sys.exit(1)

    with open(path, encoding="utf-8") as f:
        ledger = json.load(f)

    records = ledger["records"]
    errors = []

    if ledger["model_count"] != 825:
        errors.append(f"model_count={ledger['model_count']} expected 825")
    if len(records) != 825:
        errors.append(f"records count={len(records)} expected 825")

    ids = [r["canonical_model_id"] for r in records]
    seen = set()
    for mid in ids:
        if mid in seen:
            errors.append(f"Duplicate canonical_model_id: {mid}")
        seen.add(mid)

    for rec in records:
        mid = rec["canonical_model_id"]
        for sl in REQUIRED_SLICES:
            if sl not in rec.get("slices", {}):
                errors.append(f"{mid}: missing slice {sl}")
                continue
            sv = rec["slices"][sl]
            if sv.get("status") not in VALID_STATUSES:
                errors.append(f"{mid}/{sl}: invalid status {sv.get('status')!r}")
            if sv.get("status") == "verified" and not (sv.get("evidence_refs") or []):
                errors.append(f"{mid}/{sl}: verified but no evidence_refs")
            if sv.get("conflict_flag") and not sv.get("notes"):
                errors.append(f"{mid}/{sl}: conflict_flag=true but no notes")

    # Coverage summary
    counts = {sl: {"gap": 0, "evidence_pending_review": 0, "verified": 0} for sl in REQUIRED_SLICES}
    for rec in records:
        for sl in REQUIRED_SLICES:
            sv = rec.get("slices", {}).get(sl, {})
            st = sv.get("status", "gap")
            if st in counts[sl]:
                counts[sl][st] += 1

    if errors:
        for e in errors[:30]:
            print(f"  ERROR: {e}")
        sys.exit(1)

    total = len(records)
    print(f"VALIDATION PASSED: {total} models, {len(REQUIRED_SLICES)} slices each")
    print(f"  Duplicate IDs:    0")
    print(f"  Schema errors:    0")
    print()
    print(f"  {'Slice':<40} {'Gap':>6} {'Evidence':>10} {'Verified':>9}")
    print(f"  {'-'*40} {'-'*6} {'-'*10} {'-'*9}")
    for sl in REQUIRED_SLICES:
        c = counts[sl]
        print(f"  {sl:<40} {c['gap']:>6} {c['evidence_pending_review']:>10} {c['verified']:>9}")

if __name__ == "__main__":
    main()
