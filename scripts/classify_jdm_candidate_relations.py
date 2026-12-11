#!/usr/bin/env python3
"""Build a conservative semantic-triage register for manufacturer/JDM candidate pairs.

This is a reproducible review aid, not a duplicate detector or fitment decision.
Original manufacturer and JDM source records are not rewritten or merged.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path


def compare(left, right):
    if not left and not right:
        return "BOTH_UNSPECIFIED"
    if not left or not right:
        return "ONE_SIDE_UNSPECIFIED"
    return "SAME" if left == right else "DIFFERENT_REQUIRES_SCOPE_REVIEW"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source_bytes = args.input.read_bytes()
    source = json.loads(source_bytes)
    profile_map = []
    relationships = []
    counts = Counter()

    for record in source["records"]:
        has_key = bool(record.get("stable_source_profile_key_present"))
        profile_map.append({
            "manufacturer_batch_path": record["manufacturer_batch_path"],
            "canonical_model_ids": record["canonical_model_ids"],
            "source_profile_key": record.get("profile_key"),
            "stable_source_profile_key_present": has_key,
            "derived_record_ref": record["derived_record_ref"],
            "derived_record_sha256": record["derived_record_sha256"],
            "key_resolution_status": "SOURCE_PROFILE_KEY_PRESERVED" if has_key else "DERIVED_SHA256_RECORD_REFERENCE",
            "source_record_mutated": False
        })
        manufacturer_claims = record.get("configuration_claims_present", {})
        manufacturer_market = str(manufacturer_claims.get("market") or manufacturer_claims.get("market_scope") or "").strip().upper()
        manufacturer_period = str(manufacturer_claims.get("production_period") or "").strip()

        for model_id, candidates in record.get("candidate_jdm_profile_refs_by_model", {}).items():
            for candidate in candidates:
                scope = str(candidate.get("scope") or "").upper()
                model_codes = candidate.get("exact_shared_model_codes", [])
                engine_codes = candidate.get("exact_shared_engine_codes", [])
                transmission_text = candidate.get("exact_shared_transmission_text", [])
                if scope == "IMAGE_IDENTITY_ONLY":
                    classification = "IMAGE_IDENTITY_REFERENCE_ONLY"
                    rationale = "Image identity evidence only; not a vehicle-configuration claim."
                elif scope == "MODEL_ALIAS_ONLY":
                    classification = "MODEL_ALIAS_REFERENCE_ONLY"
                    rationale = "Alias evidence only; not a vehicle-configuration claim."
                elif model_codes and engine_codes:
                    classification = "MODEL_AND_ENGINE_CORROBORATION_CANDIDATE"
                    rationale = "Exact model/chassis-code and engine-code overlap; configuration and source scope still require review."
                elif model_codes:
                    classification = "MODEL_CODE_OVERLAP_ONLY"
                    rationale = "Model/chassis-code overlap without exact engine-code overlap."
                elif engine_codes and transmission_text:
                    classification = "ENGINE_AND_TRANSMISSION_OVERLAP"
                    rationale = "Engine-code and transmission-text overlap; exact model/chassis applicability remains unproven."
                elif engine_codes:
                    classification = "ENGINE_OVERLAP_ONLY"
                    rationale = "Engine-code overlap only; this does not establish the same vehicle configuration."
                elif transmission_text:
                    classification = "TRANSMISSION_TEXT_OVERLAP_ONLY"
                    rationale = "Descriptive transmission-text overlap only; not an identifier or fitment approval."
                else:
                    classification = "NO_EXACT_TOKEN_OVERLAP_CONFIG_REVIEW"
                    rationale = "No exact shared model-code, engine-code or transmission-text token; compare source claims and configuration scope manually."
                counts[classification] += 1
                jdm_claims = candidate.get("profile_claims", {})
                jdm_market = str(jdm_claims.get("market") or "").strip().upper()
                jdm_period = str(jdm_claims.get("production_period") or "").strip()
                relationships.append({
                    "canonical_model_id": model_id,
                    "manufacturer_record_ref": record["derived_record_ref"],
                    "manufacturer_profile_key": record.get("profile_key"),
                    "stable_source_profile_key_present": has_key,
                    "jdm_source_batch": candidate.get("batch"),
                    "jdm_source_profile_key": candidate.get("key"),
                    "jdm_scope": candidate.get("scope"),
                    "jdm_source_fact_status": candidate.get("source_fact_status"),
                    "jdm_publication_status": candidate.get("publication_status"),
                    "classification": classification,
                    "rationale": rationale,
                    "exact_shared_model_codes": model_codes,
                    "exact_shared_engine_codes": engine_codes,
                    "exact_shared_transmission_text": transmission_text,
                    "market_comparison": compare(manufacturer_market, jdm_market),
                    "manufacturer_market_scope": manufacturer_market or None,
                    "jdm_market_scope": jdm_market or None,
                    "production_period_comparison": compare(manufacturer_period, jdm_period),
                    "adjudication_status": "HUMAN_REVIEW_REQUIRED",
                    "duplicate_approved": False,
                    "configuration_merge_authorized": False,
                    "fitment_authorized": False,
                    "source_provenance_modified": False
                })

    relationships.sort(key=lambda row: (
        row["canonical_model_id"], row["manufacturer_record_ref"],
        row["jdm_source_batch"], row["jdm_source_profile_key"]
    ))
    expected = sum(row.get("candidate_jdm_profile_ref_count", 0) for row in source["records"])
    if len(relationships) != expected or len(relationships) != 1213:
        raise SystemExit(f"Candidate relationship count mismatch: {len(relationships)}; expected {expected} and 1213")

    unkeyed = sum(not row["stable_source_profile_key_present"] for row in profile_map)
    summary = {
        "manufacturer_profile_records": len(profile_map),
        "profiles_with_original_stable_profile_key": len(profile_map) - unkeyed,
        "profiles_without_original_stable_profile_key": unkeyed,
        "unkeyed_profiles_assigned_derived_sha256_references": unkeyed,
        "same_model_candidate_relationships_triaged": len(relationships),
        "classification_counts": dict(sorted(counts.items())),
        "duplicate_approvals": 0,
        "configuration_merges": 0,
        "fitments_created": 0,
        "production_eligible": False
    }
    payload = {
        "schema_version": "1.0.0",
        "status": "SEMANTIC_TRIAGE_COMPLETE_ADJUDICATION_PENDING",
        "source_queue_sha256": hashlib.sha256(source_bytes).hexdigest(),
        "summary": summary,
        "policy": [
            "Derived SHA-256 references resolve record identity for unkeyed manufacturer profiles without rewriting their original payloads or inventing source profile keys.",
            "A same-model relation is a candidate for review, not proof of duplicate configuration or fitment.",
            "Exact token overlap is a triage signal only; market, production period, chassis, engine, transmission, drivetrain, body and grade require source-level adjudication.",
            "No duplicate approval, configuration merge, compatibility decision, fitment creation or production promotion is authorized."
        ],
        "manufacturer_profile_key_resolution_map": profile_map,
        "candidate_relationships": relationships
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
