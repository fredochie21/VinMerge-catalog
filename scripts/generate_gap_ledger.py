"""
generate_gap_ledger.py
======================
One-shot: build the per-model gap ledger from the Phase 1 identifier slices manifest.

Usage (run from repo root):
    python scripts/generate_gap_ledger.py \
        --manifest enrichment/phase1/VINMERGE_825_IDENTIFIER_ENRICHMENT_MANIFEST_2026-09-19.json \
        --slices   enrichment/phase1/VINMERGE_825_IDENTIFIER_SLICES_2026-09-19.json \
        --out      orchestration/ledger/gap_ledger.json

The output is validated against orchestration/ledger/gap_ledger_schema.json.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

CATALOG_SHA = "21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969"

PHASE2_SLICES = [
    "vin_identity",
    "model_variant_identity",
    "oem_parts_context",
    "vin_history_context",
    "aliases_cross_reference",
    "regional_relevance",
    "provenance_confidence",
]

EXTENDED_SLICES = [
    "specs_configuration",
    "maintenance_regional",
    "fluids_engine_trans",
    "fluids_coolant",
    "battery_spec",
    "tyres_wheels",
    "imagery_rights_cleared",
]

ALL_SLICES = PHASE2_SLICES + EXTENDED_SLICES


def _slice_status_from_phase2(slice_name: str, phase2_data: dict) -> dict:
    """
    If phase2 enrichment data is available for this model+slice, mark it
    evidence_pending_review; otherwise gap.
    """
    if not phase2_data:
        return {"status": "gap", "agent_id": None, "task_id": None,
                "evidence_refs": [], "last_updated": None,
                "conflict_flag": False, "notes": None}

    slice_data = phase2_data.get("enrichment_slices", {}).get(slice_name, {})
    p2_status = slice_data.get("status", "")
    evidence = slice_data.get("evidence") or []

    if p2_status in ("completed", "research_complete") and evidence:
        return {
            "status": "evidence_pending_review",
            "agent_id": "gemini",
            "task_id": None,
            "evidence_refs": evidence[:5],  # keep first 5 refs
            "last_updated": str(date.today()),
            "conflict_flag": False,
            "notes": "Imported from phase2 enrichment",
        }
    return {"status": "gap", "agent_id": None, "task_id": None,
            "evidence_refs": [], "last_updated": None,
            "conflict_flag": False, "notes": None}


def build_ledger(manifest_path: Path, slices_path: Path) -> dict:
    with open(manifest_path, encoding="utf-8") as fh:
        manifest = json.load(fh)

    with open(slices_path, encoding="utf-8") as fh:
        slices_data = json.load(fh)

    # slices_data is a list of records keyed by canonical_model_id
    phase2_index: dict[str, dict] = {}
    if isinstance(slices_data, list):
        for rec in slices_data:
            mid = rec.get("canonical_model_id") or rec.get("id")
            if mid:
                phase2_index[mid] = rec
    elif isinstance(slices_data, dict):
        for mid, rec in slices_data.items():
            phase2_index[mid] = rec

    records = []
    for entry in phase2_index.values() if phase2_index else []:
        mid = entry.get("canonical_model_id") or entry.get("id", "unknown")
        make = entry.get("make", "")
        model = entry.get("model", "")
        year_range = entry.get("year_range", "")

        slice_map: dict = {}
        for sl in ALL_SLICES:
            if sl in PHASE2_SLICES:
                slice_map[sl] = _slice_status_from_phase2(sl, entry)
            else:
                slice_map[sl] = {
                    "status": "gap",
                    "agent_id": None,
                    "task_id": None,
                    "evidence_refs": [],
                    "last_updated": None,
                    "conflict_flag": False,
                    "notes": None,
                }

        records.append({
            "canonical_model_id": mid,
            "make": make,
            "model": model,
            "year_range": year_range,
            "slices": slice_map,
        })

    ledger = {
        "schema_version": "1.0",
        "generated_at": str(date.today()),
        "lfs_sha256": CATALOG_SHA,
        "model_count": len(records),
        "records": records,
    }
    return ledger


def main():
    parser = argparse.ArgumentParser(description="Generate VinMerge gap ledger")
    parser.add_argument(
        "--manifest",
        default="enrichment/phase1/VINMERGE_825_IDENTIFIER_ENRICHMENT_MANIFEST_2026-09-19.json",
    )
    parser.add_argument(
        "--slices",
        default="enrichment/phase1/VINMERGE_825_IDENTIFIER_SLICES_2026-09-19.json",
    )
    parser.add_argument(
        "--out",
        default="orchestration/ledger/gap_ledger.json",
    )
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    slices_path = Path(args.slices)
    out_path = Path(args.out)

    if not manifest_path.exists():
        print(f"ERROR: manifest not found: {manifest_path}", file=sys.stderr)
        sys.exit(1)
    if not slices_path.exists():
        print(f"ERROR: slices file not found: {slices_path}", file=sys.stderr)
        sys.exit(1)

    print(f"Building gap ledger from {manifest_path} + {slices_path} ...")
    ledger = build_ledger(manifest_path, slices_path)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(ledger, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    print(f"Written {len(ledger['records'])} model records to {out_path}")
    gap_counts: dict[str, int] = {sl: 0 for sl in ALL_SLICES}
    for rec in ledger["records"]:
        for sl, sv in rec["slices"].items():
            if sv["status"] == "gap":
                gap_counts[sl] = gap_counts.get(sl, 0) + 1

    print("\nGap summary:")
    for sl, cnt in sorted(gap_counts.items(), key=lambda x: -x[1]):
        pct = cnt / max(len(ledger["records"]), 1) * 100
        print(f"  {sl:35s} {cnt:4d} gaps ({pct:.0f}%)")


if __name__ == "__main__":
    main()
