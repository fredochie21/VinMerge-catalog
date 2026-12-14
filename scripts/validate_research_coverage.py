#!/usr/bin/env python3
"""Validate/update the review-only research index, without modifying the master."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "enrichment/research"
INDEX = RESEARCH / "coverage-index-825.json"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update counts and batch references after collecting evidence")
    args = parser.parse_args()
    index = read(INDEX)
    baseline = index["baseline"]
    master = (ROOT / baseline["path"]).read_bytes()
    sha = baseline["lfs_sha256"]
    require(hashlib.sha256(master).hexdigest() == sha or
            (master.startswith(b"version https://git-lfs.github.com/spec/v1\n") and
             ("oid sha256:" + sha + "\n").encode() in master), "Master baseline changed; reconcile before proceeding")
    phase1 = read(ROOT / baseline["phase1_path"])["slices"]
    ids = {rec["model_id"] for rec in phase1}
    require(len(phase1) == len(ids) == 825, "Expected 825 unique baseline IDs")
    require(len(index["records"]) == 825 and {r["model_id"] for r in index["records"]} == ids,
            "Index ID set differs from baseline")
    require(index.get("production_eligible") is False, "Research index cannot be production eligible")
    index_by_id = {r["model_id"]: r for r in index["records"]}
    phase1_by_id = {r["model_id"]: r for r in phase1}
    for ident, rec in index_by_id.items():
        require(rec["make"] == phase1_by_id[ident]["make"], f"Make mismatch: {ident}")
        require(rec["identifier_baseline_status"] == phase1_by_id[ident]["identifier_enrichment_status"], f"Identifier status mismatch: {ident}")
        require(rec["release_status"] == "NOT_APPROVED", "Research queue cannot approve production")
    details = {i: {"profiles": [], "fitments": 0, "images": 0, "maintenance": 0} for i in ids}
    batches = []
    seen_batches = set()
    seen_profiles = set()
    for path in sorted(RESEARCH.glob("*-evidence-*.json")):
        batch = read(path)
        bid = batch["batch_id"]
        require(bid not in seen_batches, f"Duplicate batch ID: {bid}")
        seen_batches.add(bid)
        require(batch["baseline_lfs_sha256"] == sha and batch["production_eligible"] is False, f"Invalid batch baseline or approval: {bid}")
        batches.append({"id": bid, "path": path.relative_to(ROOT).as_posix()})
        local_profiles = {}
        for p in batch["profiles"]:
            ident = p["canonical_model_id_candidate"]
            key = p.get("profile_key") or p.get("key")
            scope = p.get("scope_level", "DOCUMENTED_CONFIGURATION")
            require(ident in ids and key and key not in seen_profiles, f"Invalid/duplicate profile: {key}")
            require(p["publication_status"] == "PENDING_REVIEW" and p.get("production_eligible", False) is False, f"Profile is not review-only: {key}")
            require(scope in ("DOCUMENTED_CONFIGURATION", "MODEL_ALIAS_ONLY", "IMAGE_IDENTITY_ONLY"), f"Unknown scope: {key}")
            require(p.get("source_ids") and all(s in batch["sources"] for s in p["source_ids"]), f"Missing profile evidence: {key}")
            seen_profiles.add(key)
            local_profiles[key] = ident
            details[ident]["profiles"].append({"key": key, "batch": bid, "scope": scope})
        for field in ("fitments", "images", "maintenance"):
            for item in batch.get(field, []):
                ident = item.get("model_id") or local_profiles.get(item.get("profile_key"))
                require(ident in local_profiles.values(), f"Unlinked {field} record in {bid}")
                if item.get("profile_key"):
                    require(local_profiles.get(item["profile_key"]) == ident, f"Incorrect profile link in {bid}")
                if field == "maintenance":
                    require(item.get("profile_key") and item.get("category") and item.get("source_locator"), f"Missing maintenance scope in {bid}")
                require(item["status"] == "PENDING_REVIEW" and item["production_eligible"] is False, f"Non-review {field} record in {bid}")
                if field in ("fitments", "maintenance"):
                    require(item["source_id"] in batch["sources"], f"Missing application/maintenance evidence in {bid}")
                else:
                    require(item.get("source_page") and item.get("creator") and item.get("license"), f"Missing image provenance in {bid}")
                details[ident][field] += 1
    for ident, rec in index_by_id.items():
        detail = details[ident]
        conf = sum(p["scope"] == "DOCUMENTED_CONFIGURATION" for p in detail["profiles"])
        alias = sum(p["scope"] == "MODEL_ALIAS_ONLY" for p in detail["profiles"])
        fit = detail["fitments"]
        image = detail["images"]
        maintenance = detail["maintenance"]
        expected = {"evidence_profiles": sorted(detail["profiles"], key=lambda p: p["key"]),
                    "documented_configuration_count": conf, "alias_only_count": alias,
                    "fitment_evidence_count": fit, "image_candidate_count": image, "maintenance_evidence_count": maintenance,
                    "maintenance_status": "EVIDENCE_PENDING_REVIEW" if maintenance else "RESEARCH_REQUIRED",
                    "technical_status": "SOURCE_DOCUMENTED_PARTIAL" if conf else "ALIAS_DOCUMENTED_ONLY" if alias else "RESEARCH_REQUIRED",
                    "fitment_status": "EVIDENCE_PENDING_REVIEW" if fit else "RESEARCH_REQUIRED",
                    "imagery_status": "LICENSE_RECORDED_PENDING_REVIEW" if image else "RESEARCH_REQUIRED"}
        for key, value in expected.items():
            if args.write:
                rec[key] = value
            else:
                actual = rec[key]
                if key == "evidence_profiles":
                    actual = sorted(actual, key=lambda p: p["key"])
                require(actual == value, f"Stale {key}: {ident}")
    records = index["records"]
    expected_summary = {
        "total_models": len(records), "makes": len({r["make"] for r in records}),
        "phase2_discovery_status": dict(Counter(r["prior_discovery_status"] for r in records)),
        "models_with_source_documented_configuration": sum(r["documented_configuration_count"] > 0 for r in records),
        "models_with_alias_only_evidence": sum(r["alias_only_count"] > 0 and not r["documented_configuration_count"] for r in records),
        "models_with_any_new_evidence": sum(any(p["scope"] != "IMAGE_IDENTITY_ONLY" for p in r["evidence_profiles"]) for r in records),
        "models_with_fitment_evidence": sum(r["fitment_evidence_count"] > 0 for r in records),
        "fitment_evidence_records": sum(r["fitment_evidence_count"] for r in records),
        "models_with_image_candidates": sum(r["image_candidate_count"] > 0 for r in records),
        "image_candidates": sum(r["image_candidate_count"] for r in records),
        "models_with_maintenance_evidence": sum(r["maintenance_evidence_count"] > 0 for r in records),
        "maintenance_evidence_records": sum(r["maintenance_evidence_count"] for r in records),
        "release_approved_models": 0, "priority_counts": dict(Counter(str(r["priority"]) for r in records)),
    }
    if args.write:
        index["summary"].update(expected_summary)
        index["evidence_batches"] = batches
        INDEX.write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
        require(all(index["summary"].get(k) == v for k,v in expected_summary.items()), "Index summary stale")
        require(sorted(index["evidence_batches"], key=lambda b:b["id"]) == sorted(batches, key=lambda b:b["id"]), "Batch references stale")
    print(json.dumps(expected_summary, indent=2))

if __name__ == "__main__":
    main()
