"""Read-only component coverage overlay on the canonical gap ledger and existing queue.

An existing verified *slice* is not verified component evidence. Every model
starts at gap until scoped evidence is reviewed. Never edits reservations.
"""
import argparse
import json
from pathlib import Path

SLICES = ("specs_configuration", "oem_parts_context", "fluids_engine_trans", "maintenance_regional", "aliases_cross_reference", "imagery_rights_cleared")
ACTIVE = {"queued", "claimed", "in_progress", "checkpoint", "awaiting_review"}
REQUIREMENTS = ["engine_code", "transmission_code", "assembly_number", "hybrid_architecture",
                "donor_configuration", "verified_interchange", "label_photo", "component_maintenance"]


def build_report(ledger, tasks):
    ids = [r["canonical_model_id"] for r in ledger["records"]]
    if len(ids) != 825 or len(set(ids)) != 825 or ledger["model_count"] != 825:
        raise ValueError("Expected 825 unique canonical models")
    reservations = {}
    for task in tasks:
        if task["status"] in ACTIVE and set(task["slices"]) & set(SLICES):
            for mid in task["model_ids"]:
                reservations.setdefault(mid, []).append(task["task_id"])
    return {
        "schema_version": "1.0.0", "model_count": len(ids), "production_eligible": False,
        "records": [{"canonical_model_id": mid,
                     "component_status": "gap", "requirements": REQUIREMENTS,
                     "existing_slices": list(SLICES),
                     "active_task_ids": sorted(set(reservations.get(mid, []))),
                     "assignment": "coordinate_existing_worker" if mid in reservations else "unassigned"}
                    for mid in ids]
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ledger", type=Path, default=Path("orchestration/ledger/gap_ledger.json"))
    p.add_argument("--queue", type=Path, default=Path("orchestration/task_queue/tasks"))
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    tasks = [json.loads(path.read_text()) for path in args.queue.glob("task-*.json")]
    report = build_report(json.loads(args.ledger.read_text()), tasks)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"{report['model_count']} models; {sum(bool(r['active_task_ids']) for r in report['records'])} existing reservations; no production claims")


if __name__ == "__main__":
    main()
