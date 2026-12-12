#!/usr/bin/env python3
"""Build a reference-only enrichment worklist for all remaining unreserved models."""
import argparse
import json
from pathlib import Path

PRIORITY_MAKES = [
    "TOYOTA", "NISSAN", "SUBARU", "HONDA", "MAZDA", "MITSUBISHI",
    "SUZUKI", "ISUZU", "DAIHATSU", "HYUNDAI", "KIA"
]


def evidence_row(model, work_class, batch_path=None, batch_order=None):
    refs = model.get("jdm_evidence_profiles", [])
    return {
        "canonical_model_id": model["canonical_model_id"],
        "make": model["make"],
        "work_class": work_class,
        "manufacturer_batch_path": batch_path,
        "manufacturer_batch_order": batch_order,
        "jdm_documented_configuration_count": model.get("jdm_documented_configuration_count", 0),
        "jdm_fitment_evidence_count": model.get("jdm_fitment_evidence_count", 0),
        "jdm_maintenance_evidence_count": model.get("jdm_maintenance_evidence_count", 0),
        "jdm_image_candidate_count": model.get("jdm_image_candidate_count", 0),
        "jdm_evidence_profile_refs": refs,
        "jdm_release_status": model.get("jdm_release_status"),
        "source_payload_copied": False,
        "authoritative_completion_credit": False,
        "production_eligible": False
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--output", type=Path, default=Path("/tmp/unprofiled-model-jdm-enrichment-worklist-2026-12-11.json"))
    args = ap.parse_args()
    root = args.root
    index = json.loads((root / "orchestration/ledger/manufacturer_research_checkpoint_index_2026-12-11.json").read_text(encoding="utf-8"))
    crosswalk = json.loads((root / "orchestration/ledger/jdm_evidence_pilot_825_crosswalk_2026-12-11.json").read_text(encoding="utf-8"))
    by_id = {row["canonical_model_id"]: row for row in crosswalk["models"]}
    reserved = set()
    reservations = []
    for task in index.get("existing_agent_reservations", []):
        ids = task.get("model_ids", [])
        reserved.update(ids)
        reservations.append({
            "task_id": task["task_id"], "agent_id": task["agent_id"],
            "status": task["status"], "model_ids": ids,
            "reservation_preserved": True
        })

    batched = []
    batch_model_ids = set()
    for order, batch_meta in enumerate(index["batches"]):
        path = root / batch_meta["path"]
        batch = json.loads(path.read_text(encoding="utf-8"))
        batch_model_ids.update(row["canonical_model_id"] for row in batch.get("canonical_models", []))
        for model_id in batch.get("not_yet_researched", []):
            model = by_id[model_id]
            batched.append(evidence_row(model, "BATCHED_UNPROFILED", batch_meta["path"], order))

    outside_namespaces = {}
    for make in index.get("remaining_manufacturers", []):
        for model_id in make.get("canonical_model_ids", []):
            outside_namespaces.setdefault(model_id, set()).add(make["make"])
    outside = []
    for model_id, make_names in sorted(outside_namespaces.items()):
        if model_id in batch_model_ids or model_id in reserved:
            continue
        row = evidence_row(by_id[model_id], "OUTSIDE_BATCH_UNRESERVED")
        row["make_namespace_candidates"] = sorted(make_names)
        row["make"] = next(iter(make_names)) if len(make_names) == 1 else None
        row["duplicate_listing_count"] = len(make_names)
        outside.append(row)

    if len(batched) != index["totals"]["canonical_models_in_batches_not_yet_profiled"]:
        raise SystemExit(f"Batched unprofiled model count does not match the committed index: {len(batched)}")
    if len(outside) != index["totals"]["remaining_models_not_reserved"]:
        raise SystemExit(f"Outside-batch unreserved model count does not match the committed index: {len(outside)}")
    if len(reserved) != index["totals"]["reserved_by_existing_agent_task"]:
        raise SystemExit(f"Gemini reservation drift: {len(reserved)} reserved IDs")

    prior_worklist = root / "enrichment/research/reviews/unprofiled-model-jdm-enrichment-worklist-2026-12-11.json"
    completed_packages = []
    supplemental_packages = []
    if prior_worklist.exists():
        prior = json.loads(prior_worklist.read_text(encoding="utf-8"))
        completed_packages = prior.get("completed_model_packages", [])
        supplemental_packages = prior.get("supplemental_model_enrichment_packages", [])
    missing_refs = [x["canonical_model_id"] for x in batched + outside if not x["jdm_evidence_profile_refs"]]
    if missing_refs:
        raise SystemExit(f"Missing JDM evidence crosswalk references for remaining models: {missing_refs[:20]}")

    rank = {make: i for i, make in enumerate(PRIORITY_MAKES)}
    batched.sort(key=lambda x: (rank.get(x["make"], len(rank)), x["manufacturer_batch_order"], x["canonical_model_id"]))
    outside.sort(key=lambda x: (rank.get(x["make"], len(rank)), x["make"], x["canonical_model_id"]))
    for i, row in enumerate(batched + outside, 1):
        row["research_sequence"] = i

    payload = {
        "schema_version": "1.0.0",
        "checkpoint": "VINMERGE_UNPROFILED_MODEL_JDM_WORKLIST_2026-12-11",
        "status": "REFERENCE_ONLY_WORKLIST_READY_FOR_SOURCE_CLAIM_REVIEW",
        "summary": {
            "canonical_models": index["totals"]["canonical_models"],
            "batched_unprofiled_models": len(batched),
            "outside_batch_unreserved_models": len(outside),
            "unreserved_models_in_worklist": len(batched) + len(outside),
            "gemini_reserved_models": len(reserved),
            "models_with_jdm_configuration_refs": len(batched) + len(outside),
            "jdm_fitment_evidence_records_total": crosswalk["summary"]["jdm_fitment_records"],
            "jdm_maintenance_evidence_records_total": crosswalk["summary"]["jdm_maintenance_records"],
            "jdm_image_candidates_total": crosswalk["summary"]["jdm_image_candidates"],
            "source_payloads_copied": 0,
            "authoritative_completion_credit": 0,
            "production_eligible": False
        },
        "priority_make_order": PRIORITY_MAKES,
        "gemini_reservations": reservations,
        "completed_model_packages": completed_packages,
        "supplemental_model_enrichment_packages": supplemental_packages,
        "batched_unprofiled_models": batched,
        "outside_batch_unreserved_models": outside,
        "policy": [
            "The 20 existing Gemini reservations remain reserved and are excluded from the unreserved worklist.",
            "JDM references are pointers to existing evidence-pilot source records; no payloads are copied or counted as completed.",
            "Review claims against exact market, production period, chassis/model code, engine, transmission, drivetrain, body and grade before creating or promoting manufacturer profiles.",
            "Do not automatically merge candidate configurations, create fitment, or change authoritative gap-ledger status."
        ]
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))


if __name__ == "__main__":
    main()
