#!/usr/bin/env python3
"""Validate manufacturer batch coverage against the authoritative 825-model gap ledger.

Run from a repository checkout:
  python scripts/validate_manufacturer_batch_coverage.py

This check is read-only. It prevents model omission, cross-manufacturer assignment,
and duplicate coverage across research batches.
"""
from __future__ import annotations
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def profile_model_ids(profile: dict) -> set[str]:
    if profile.get("canonical_model_ids"):
        return set(profile["canonical_model_ids"])
    value = profile.get("canonical_model_id") or profile.get("model_id")
    return {value} if value else set()


def main() -> int:
    ledger_path = ROOT / "orchestration/ledger/gap_ledger.json"
    ledger = read_json(ledger_path)
    records = ledger.get("records", [])
    if ledger.get("model_count") != 825 or len(records) != 825:
        raise SystemExit("FAIL: gap ledger must contain exactly 825 canonical models")

    by_id = {r["canonical_model_id"]: r for r in records}
    if len(by_id) != 825:
        raise SystemExit("FAIL: duplicate canonical_model_id in gap ledger")

    batch_paths = sorted((ROOT / "enrichment/research").glob("*-export-configurations-batch-*.json"))
    if not batch_paths:
        raise SystemExit("FAIL: no manufacturer research batch files found")

    errors = []
    covered_ids: set[str] = set()
    covered_makes: set[str] = set()
    totals = Counter()
    for path in batch_paths:
        batch = read_json(path)
        rows = batch.get("canonical_models")
        if not isinstance(rows, list):
            errors.append(f"{path.name}: canonical_models list missing")
            continue
        ids = [row.get("canonical_model_id") for row in rows]
        if not ids or any(not mid for mid in ids):
            errors.append(f"{path.name}: empty or malformed canonical model list")
            continue
        if len(ids) != len(set(ids)):
            errors.append(f"{path.name}: repeated model ID within batch")

        makes = {by_id[mid]["make"] for mid in ids if mid in by_id}
        unknown = sorted(set(ids) - set(by_id))
        if unknown:
            errors.append(f"{path.name}: IDs not in gap ledger: {unknown}")
        if len(makes) != 1:
            errors.append(f"{path.name}: batch must contain exactly one manufacturer; found {sorted(makes)}")
            continue
        make = next(iter(makes))
        if make in covered_makes:
            errors.append(f"{path.name}: manufacturer {make} already has another batch")
        covered_makes.add(make)

        expected_ids = {r["canonical_model_id"] for r in records if r["make"] == make}
        if set(ids) != expected_ids:
            missing = sorted(expected_ids - set(ids))
            extra = sorted(set(ids) - expected_ids)
            errors.append(f"{path.name}: {make} scope incomplete; missing={missing}, extra={extra}")

        overlap = covered_ids.intersection(ids)
        if overlap:
            errors.append(f"{path.name}: model IDs already covered by another batch: {sorted(overlap)}")
        covered_ids.update(ids)

        profiles = batch.get("documented_profiles", batch.get("profiles", []))
        profile_ids = set().union(*(profile_model_ids(p) for p in profiles)) if profiles else set()
        if not profile_ids.issubset(set(ids)):
            errors.append(f"{path.name}: profile references models outside batch: {sorted(profile_ids - set(ids))}")

        not_yet = set(batch.get("not_yet_researched", []))
        status_not_yet = {
            row["canonical_model_id"] for row in rows
            if row.get("status") == "NOT_YET_RESEARCHED"
        }
        if not_yet != status_not_yet:
            errors.append(f"{path.name}: not_yet_researched list differs from canonical_models status")

        totals["batches"] += 1
        totals["canonical_models"] += len(ids)
        totals["profile_records"] += len(profiles)
        totals["canonical_models_with_profiles"] += len(profile_ids)
        totals["canonical_models_not_yet_profiled"] += len(not_yet)

    totals["unbatched_models"] = len(set(by_id) - covered_ids)
    totals["unbatched_manufacturers"] = len({r["make"] for r in records} - covered_makes)
    if len(covered_ids) + totals["unbatched_models"] != 825:
        errors.append("Coverage arithmetic does not reconcile to 825")

    if errors:
        print(f"FAIL: {len(errors)} manufacturer coverage error(s)")
        for error in errors[:100]:
            print(" - " + error)
        return 1

    print("PASS: manufacturer batch coverage reconciles exactly to the 825-model gap ledger.")
    print(json.dumps(dict(totals), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
