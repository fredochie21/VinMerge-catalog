#!/usr/bin/env python3
"""Rebuild the cumulative 825-model progress ledger from the authoritative gap ledger.

Usage:
  python scripts/build_progress_ledger.py
  python scripts/build_progress_ledger.py --ledger orchestration/ledger/gap_ledger.json --output orchestration/ledger/progress_ledger_825_2026-12-11.json
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", type=Path, default=ROOT / "orchestration/ledger/gap_ledger.json")
    parser.add_argument("--output", type=Path, default=ROOT / "orchestration/ledger/progress_ledger_825_2026-12-11.json")
    args = parser.parse_args()

    ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
    if ledger.get("model_count") != 825 or len(ledger.get("records", [])) != 825:
        raise SystemExit("Expected exactly 825 canonical model records")

    required_slices = list(ledger["records"][0]["slices"])
    records = []
    counts = {
        "researched": 0,
        "partially_verified": 0,
        "fully_verified": 0,
        "integration_ready": 0,
        "unresearched": 0,
    }

    for rec in ledger["records"]:
        slices = rec["slices"]
        if set(slices) != set(required_slices):
            raise SystemExit(f"{rec.get('canonical_model_id')}: slice set differs from baseline")
        verified = [k for k, v in slices.items() if v.get("status") == "verified"]
        pending = [k for k, v in slices.items() if v.get("status") in {"evidence_pending_review", "in_progress"}]
        gaps = [k for k, v in slices.items() if v.get("status") == "gap"]

        if len(verified) == len(required_slices):
            status = "fully_verified"
        elif verified:
            status = "partially_verified"
        elif pending:
            status = "researched"
        else:
            status = "unresearched"

        # Integration readiness is a separate release gate; never inferred from research.
        integration_ready = False
        counts[status] += 1
        records.append({
            "canonical_model_id": rec["canonical_model_id"],
            "make": rec.get("make"),
            "model": rec.get("model"),
            "status": status,
            "verified_slices": len(verified),
            "pending_review_slices": len(pending),
            "gap_slices": len(gaps),
            "pending_review_slice_names": pending,
            "gap_slice_names": gaps,
            "agent_assignments": sorted({v.get("agent_id") for v in slices.values() if v.get("agent_id")}),
            "integration_ready": integration_ready,
        })

    if len({r["canonical_model_id"] for r in records}) != 825:
        raise SystemExit("Canonical model IDs are not unique")

    out = {
        "schema_version": "1.0",
        "generated_at": "2026-12-11",
        "source": {
            "repository": "fredochie21/VinMerge-catalog",
            "branch": "main",
            "commit": "978db851999e289414340107c7391fdaff506925",
            "ledger_path": str(args.ledger.relative_to(ROOT)) if args.ledger.is_relative_to(ROOT) else str(args.ledger),
            "ledger_generated_at": ledger.get("generated_at"),
        },
        "canonical_model_count": 825,
        "required_slices": required_slices,
        "classification_rules": {
            "researched": "At least one evidence_pending_review or in_progress slice and no verified slice; not approval.",
            "partially_verified": "At least one verified slice but fewer than all required slices verified/not_applicable.",
            "fully_verified": "All required slices are verified or explicitly not_applicable with evidence.",
            "integration_ready": "Fully verified plus independent integration review and release gates; never inferred from research status.",
            "unresearched": "All required slices remain gap.",
        },
        "counts": counts,
        "records": records,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(json.dumps(counts, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
