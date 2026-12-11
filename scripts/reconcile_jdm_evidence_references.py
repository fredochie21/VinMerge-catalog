#!/usr/bin/env python3
"""Reconcile JDM evidence-pilot profile references against research-branch profiles.

Read-only. Does not copy evidence, modify catalogue records, or award completion.
Run after fetching origin/enrich/evidence-pilot-jdm-2026-12-06.
"""
from __future__ import annotations

import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_REF = "origin/enrich/evidence-pilot-jdm-2026-12-06"
CROSSWALK_PATH = ROOT / "orchestration/ledger/jdm_evidence_pilot_825_crosswalk_2026-12-11.json"
INDEX_PATH = ROOT / "orchestration/ledger/manufacturer_research_checkpoint_index_2026-12-11.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def git_json(ref: str, path: str):
    raw = subprocess.run(
        ["git", "show", f"{ref}:{path}"],
        check=True, capture_output=True, text=True, encoding="utf-8"
    ).stdout
    return json.loads(raw)


def main() -> int:
    crosswalk = load_json(CROSSWALK_PATH)
    index = load_json(INDEX_PATH)
    xrows = crosswalk["models"]
    assert len(xrows) == 825
    expected_refs = {}
    for model in xrows:
        mid = model["canonical_model_id"]
        for item in model.get("jdm_evidence_profiles", []):
            key = item["key"]
            pair = (item["batch"], key)
            if pair in expected_refs:
                raise SystemExit(f"Duplicate crosswalk reference: {pair}")
            expected_refs[pair] = mid

    pilot_profiles = {}
    pilot_missing_keys = []
    pilot_key_duplicates = []
    pilot_key_to_batch = {}
    fitment_count = maintenance_count = image_count = 0
    batch_file_count = 0
    for batch_meta in crosswalk["source_evidence_batches"]:
        batch_id, path = batch_meta["id"], batch_meta["path"]
        batch = git_json(SOURCE_REF, path)
        batch_file_count += 1
        fitment_count += len(batch.get("fitments", []))
        image_count += len(batch.get("images", []))
        maintenance_count += sum(
            len(batch.get(k, []))
            for k in ("maintenance", "maintenance_records", "service_records")
        )
        for profile in batch.get("profiles", []):
            key = profile.get("profile_key") or profile.get("key")
            if not key:
                pilot_missing_keys.append({"batch": batch_id, "fields": sorted(profile.keys()), "model": profile.get("canonical_model_id_candidate") or profile.get("model")})
                continue
            pair = (batch_id, key)
            if pair in pilot_profiles:
                pilot_key_duplicates.append({"batch": batch_id, "key": key, "issue": "duplicate_key_within_batch"})
            if key in pilot_key_to_batch:
                pilot_key_duplicates.append({"key": key, "first_batch": pilot_key_to_batch[key], "second_batch": batch_id, "issue": "duplicate_key_across_batches"})
            else:
                pilot_key_to_batch[key] = batch_id
            pilot_profiles[pair] = profile

    missing_payload_refs = sorted(set(expected_refs) - set(pilot_profiles))
    orphan_payload_profiles = sorted(set(pilot_profiles) - set(expected_refs))
    candidate_mismatches = []
    for pair, model_id in expected_refs.items():
        profile = pilot_profiles.get(pair)
        if profile:
            candidate = profile.get("canonical_model_id_candidate")
            if candidate and candidate != model_id:
                candidate_mismatches.append({
                    "batch": pair[0], "key": pair[1],
                    "crosswalk_model": model_id, "payload_candidate": candidate
                })

    manufacturer_keys = {}
    manufacturer_key_duplicates = []
    manufacturer_missing_keys = []
    manufacturer_profile_records = 0
    for batch_meta in index["batches"]:
        batch = load_json(ROOT / batch_meta["path"])
        profiles = batch.get("documented_profiles", batch.get("profiles", []))
        manufacturer_profile_records += len(profiles)
        for profile in profiles:
            key = profile.get("profile_key")
            if not key:
                manufacturer_missing_keys.append({
                    "path": batch_meta["path"],
                    "fields": sorted(profile.keys()),
                    "model": profile.get("canonical_model_id") or profile.get("model_id")
                })
                continue
            if key in manufacturer_keys:
                manufacturer_key_duplicates.append({
                    "key": key, "issue": "duplicate_key",
                    "first": manufacturer_keys[key], "second": batch_meta["path"]
                })
            manufacturer_keys[key] = batch_meta["path"]

    exact_key_overlap = sorted(set(key for _, key in pilot_profiles) & set(manufacturer_keys))
    summary = {
        "source_branch": SOURCE_REF,
        "source_batches_expected": len(crosswalk["source_evidence_batches"]),
        "source_batches_read": batch_file_count,
        "crosswalk_profile_references": len(expected_refs),
        "payload_profile_records": len(pilot_profiles),
        "unique_crosswalk_profile_keys": len({key for _, key in expected_refs}),
        "missing_payload_references": len(missing_payload_refs),
        "orphan_payload_profiles": len(orphan_payload_profiles),
        "payload_model_candidate_mismatches": len(candidate_mismatches),
        "pilot_missing_profile_keys": len(pilot_missing_keys),
        "pilot_duplicate_profile_keys": len(pilot_key_duplicates),
        "pilot_duplicate_profile_key_examples": pilot_key_duplicates[:10],
        "manufacturer_batches": len(index["batches"]),
        "manufacturer_profile_records": manufacturer_profile_records,
        "manufacturer_profiles_missing_profile_key": len(manufacturer_missing_keys),
        "manufacturer_unkeyed_profile_examples": manufacturer_missing_keys[:10],
        "manufacturer_duplicate_profile_keys": len(manufacturer_key_duplicates),
        "exact_profile_key_overlap_between_branches": len(exact_key_overlap),
        "fitment_records_read_from_source_batches": fitment_count,
        "maintenance_records_read_from_source_batches": maintenance_count,
        "image_candidates_read_from_source_batches": image_count,
        "indexed_fitment_records": crosswalk["summary"]["jdm_fitment_records"],
        "indexed_maintenance_records": crosswalk["summary"]["jdm_maintenance_records"],
        "indexed_image_candidates": crosswalk["summary"]["jdm_image_candidates"],
        "payloads_copied": 0,
        "authoritative_completion_credit": 0,
        "production_eligible": False
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    if missing_payload_refs:
        print("Missing crosswalk references:", json.dumps(missing_payload_refs[:20]))
    if pilot_missing_keys:
        print("Source profiles without profile_key:", json.dumps(pilot_missing_keys[:10]))
    if manufacturer_missing_keys:
        print("Manufacturer profiles without profile_key:", json.dumps(manufacturer_missing_keys[:10]))
    if missing_payload_refs or orphan_payload_profiles or candidate_mismatches or pilot_key_duplicates or manufacturer_key_duplicates:
        print("FAIL: source/crosswalk/profile-key reconciliation requires review.")
        return 1
    if len(expected_refs) != len(pilot_profiles):
        print("FAIL: crosswalk reference count does not equal source profile payload count.")
        return 1
    if fitment_count != summary["indexed_fitment_records"]:
        print("WARN: fitment payload array count differs from indexed total; inspect source record schema.")
    if maintenance_count != summary["indexed_maintenance_records"]:
        print("WARN: maintenance payload array count differs from indexed total; inspect source record schema.")
    if image_count != summary["indexed_image_candidates"]:
        print("WARN: image payload array count differs from indexed total; inspect source record schema.")
    print("PASS: every crosswalk profile reference resolves to its exact source batch/key; no payload imported.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
