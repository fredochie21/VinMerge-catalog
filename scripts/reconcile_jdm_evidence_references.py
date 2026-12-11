#!/usr/bin/env python3
"""Reconcile JDM evidence-pilot profile references against research-branch profiles.

Read-only. Does not copy evidence, modify catalogue records, or award completion.
Run after fetching origin/enrich/evidence-pilot-jdm-2026-12-06.
"""
from __future__ import annotations

import json
import hashlib
import argparse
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


def _strings(value):
    if value is None:
        return set()
    if isinstance(value, str):
        return {value.strip().upper()} if value.strip() else set()
    if isinstance(value, list):
        out = set()
        for item in value:
            out.update(_strings(item))
        return out
    return set()


def _codes_from_engine(value):
    if isinstance(value, str):
        return {value.strip().upper()} if value.strip() else set()
    if isinstance(value, dict):
        return _strings(value.get("code") or value.get("engine_code") or value.get("engine"))
    if isinstance(value, list):
        out = set()
        for item in value:
            out.update(_codes_from_engine(item))
        return out
    return set()


def _manufacturer_claim_tokens(profile):
    codes = _strings(profile.get("model_codes")) | _strings(profile.get("type_code"))
    engines = _codes_from_engine(profile.get("engine")) | _codes_from_engine(profile.get("engine_options"))
    transmissions = _strings(profile.get("transmission")) | _strings(profile.get("transmissions")) | _strings(profile.get("transmission_codes"))
    for item in profile.get("engine_options", []) if isinstance(profile.get("engine_options"), list) else []:
        if isinstance(item, dict):
            transmissions |= _strings(item.get("transmission")) | _strings(item.get("transmissions"))
    for item in profile.get("variants", []) if isinstance(profile.get("variants"), list) else []:
        if isinstance(item, dict):
            engines |= _codes_from_engine(item.get("engine"))
            transmissions |= _strings(item.get("transmission")) | _strings(item.get("transmissions"))
    return codes, engines, transmissions


def _jdm_claim_tokens(profile):
    claims = profile.get("claims") if isinstance(profile.get("claims"), dict) else {}
    codes = (_strings(profile.get("model_codes")) | _strings(profile.get("type_code")) |
             _strings(profile.get("frame_prefix")) | _strings(claims.get("frame_codes")) |
             _strings(claims.get("chassis_codes")) | _strings(claims.get("model_codes")))
    engines = (_codes_from_engine(profile.get("engine")) | _codes_from_engine(profile.get("engine_code")) |
               _codes_from_engine(profile.get("engine_codes")) | _codes_from_engine(claims.get("engine")) |
               _codes_from_engine(claims.get("engine_code")))
    transmissions = (_strings(profile.get("transmission")) | _strings(profile.get("transmission_codes")) |
                     _strings(claims.get("transmission_as_reported")))
    return codes, engines, transmissions

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--review-output", type=Path, default=Path("/tmp/jdm-manufacturer-claim-review-queue-2026-12-11.json"))
    args = parser.parse_args()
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
    pilot_by_model = defaultdict(list)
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
            candidate_model = profile.get("canonical_model_id_candidate")
            if candidate_model:
                pilot_claim_fields = ("market", "model", "generation", "model_codes", "type_code",
                                      "frame_prefix", "engine", "engine_code", "engine_codes",
                                      "transmission", "transmission_codes", "drivetrain", "body",
                                      "production_period", "model_year", "source_ids", "claims")
                pilot_by_model[candidate_model].append({
                    "batch": batch_id,
                    "key": key,
                    "scope": profile.get("scope_level") or profile.get("document_scope"),
                    "source_fact_status": profile.get("source_fact_status"),
                    "publication_status": profile.get("publication_status"),
                    "profile_claims": {field: profile[field] for field in pilot_claim_fields if field in profile}
                })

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
    manufacturer_review_queue = []
    for batch_meta in index["batches"]:
        batch = load_json(ROOT / batch_meta["path"])
        profiles = batch.get("documented_profiles", batch.get("profiles", []))
        manufacturer_profile_records += len(profiles)
        for profile in profiles:
            key = profile.get("profile_key")
            model_ids = profile.get("canonical_model_ids") or [profile.get("canonical_model_id") or profile.get("model_id")]
            model_ids = [mid for mid in model_ids if mid]
            canonical_profile = json.dumps(profile, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
            digest = hashlib.sha256(canonical_profile).hexdigest()
            manufacturer_codes, manufacturer_engines, manufacturer_transmissions = _manufacturer_claim_tokens(profile)
            candidate_refs_by_model = {}
            candidate_refs = []
            for mid in model_ids:
                enriched_refs = []
                for ref in pilot_by_model.get(mid, []):
                    jdm_codes, jdm_engines, jdm_transmissions = _jdm_claim_tokens(ref["profile_claims"])
                    candidate = {
                        **ref,
                        "exact_shared_model_codes": sorted(manufacturer_codes & jdm_codes),
                        "exact_shared_engine_codes": sorted(manufacturer_engines & jdm_engines),
                        "exact_shared_transmission_text": sorted(manufacturer_transmissions & jdm_transmissions)
                    }
                    enriched_refs.append(candidate)
                    candidate_refs.append(candidate)
                candidate_refs_by_model[mid] = enriched_refs
            claim_fields = ("family", "generation", "market", "market_scope", "production_period",
                            "model_codes", "type_code", "engine", "engine_options", "powertrain",
                            "transmission", "transmission_codes", "drivetrain", "body", "variants",
                            "source_ids", "status")
            manufacturer_review_queue.append({
                "manufacturer_batch_path": batch_meta["path"],
                "canonical_model_id": model_ids[0] if len(model_ids) == 1 else None,
                "canonical_model_ids": model_ids,
                "profile_key": key,
                "derived_record_ref": "sha256:" + digest,
                "derived_record_sha256": digest,
                "stable_source_profile_key_present": bool(key),
                "candidate_jdm_profile_refs_by_model": candidate_refs_by_model,
                "candidate_jdm_profile_ref_count": len(candidate_refs),
                "candidate_match_status": "MODEL_LEVEL_CANDIDATES_REQUIRING_CONFIGURATION_REVIEW" if candidate_refs else "NO_JDM_CROSSWALK_CANDIDATE",
                "configuration_claims_present": {field: profile[field] for field in claim_fields if field in profile}
            })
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
    review_candidate_pairs = [ref for record in manufacturer_review_queue for refs in record["candidate_jdm_profile_refs_by_model"].values() for ref in refs]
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
        "manufacturer_review_queue_records": len(manufacturer_review_queue),
        "manufacturer_review_queue_unkeyed_records": sum(not x["stable_source_profile_key_present"] for x in manufacturer_review_queue),
        "manufacturer_review_queue_records_with_same_model_jdm_candidates": sum(bool(x["candidate_jdm_profile_ref_count"]) for x in manufacturer_review_queue),
        "manufacturer_review_queue_unique_canonical_model_ids": len({mid for x in manufacturer_review_queue for mid in x["canonical_model_ids"]}),
        "same_model_candidate_pairs": len(review_candidate_pairs),
        "candidate_pairs_with_exact_model_code_overlap": sum(bool(x["exact_shared_model_codes"]) for x in review_candidate_pairs),
        "candidate_pairs_with_exact_engine_code_overlap": sum(bool(x["exact_shared_engine_codes"]) for x in review_candidate_pairs),
        "candidate_pairs_with_both_model_and_engine_code_overlap": sum(bool(x["exact_shared_model_codes"]) and bool(x["exact_shared_engine_codes"]) for x in review_candidate_pairs),
        "candidate_pairs_with_exact_transmission_text_overlap": sum(bool(x["exact_shared_transmission_text"]) for x in review_candidate_pairs),
        "manufacturer_records_with_any_exact_model_or_engine_overlap": sum(any(ref["exact_shared_model_codes"] or ref["exact_shared_engine_codes"] for refs in x["candidate_jdm_profile_refs_by_model"].values() for ref in refs) for x in manufacturer_review_queue),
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
    args.review_output.parent.mkdir(parents=True, exist_ok=True)
    review_payload = {
        "schema_version": "1.0.0",
        "status": "RESEARCH_REVIEW_QUEUE_NOT_DEDUPLICATED",
        "source_branch": SOURCE_REF,
        "authoritative_branch": "research/audit-continuation-2026-12-11",
        "records": manufacturer_review_queue,
        "policy": "Derived SHA-256 references identify immutable manufacturer profile payloads without rewriting them. Same canonical model creates a candidate review relation only; it is not evidence of duplicate configuration or fitment."
    }
    args.review_output.write_text(json.dumps(review_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    summary["review_queue_output"] = str(args.review_output)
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
