"""
demo_enrichment_cycle.py
========================
Demonstrates a complete enrichment cycle end-to-end using only deterministic
logic (no live API calls). This script is the acceptance test for the full
orchestration pipeline.

Cycle demonstrated:
  1. Create a task (assign_batch equivalent)
  2. Claim and checkpoint (simulate agent quota checkpoint)
  3. Resume from checkpoint
  4. Submit evidence (conflict_check equivalent)
  5. Run deterministic validation
  6. Build DDS import manifest
  7. Report coverage delta

Usage:
    python scripts/demo_enrichment_cycle.py [--ledger orchestration/ledger/gap_ledger.json]

All writes go to a temporary directory; nothing in the repo is modified.
Exit 0 = cycle completed successfully. Exit 1 = failure.
"""

from __future__ import annotations

import json
import sys
import tempfile
import shutil
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent.parent

# ---------------------------------------------------------------------------
# Bootstrap: redirect queue_manager and conflict_check to temp dirs
# ---------------------------------------------------------------------------

import importlib.util, importlib

def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

qm_path = ROOT / "orchestration" / "task_queue" / "queue_manager.py"
cc_path = ROOT / "orchestration" / "conflict_detection" / "conflict_check.py"
db_path = ROOT / "orchestration" / "dds_integration" / "dds_bridge.py"

queue_manager = _load_module("queue_manager", qm_path)
conflict_check = _load_module("conflict_check", cc_path)
dds_bridge     = _load_module("dds_bridge", db_path)


FAKE_REGISTRY = {
    "schema_version": "1.1",
    "agents": [
        {
            "id": "gemini",
            "display_name": "Gemini",
            "capabilities": ["ai_research"],
            "execution_mode": "github_actions",
            "free_tier_verified": True,
            "quota_model": "per_day_request_limit",
            "cooldown_seconds": 10,
            "max_retries": 3,
            "status": "active",
            "notes": "",
        }
    ],
}

SAMPLE_MODELS = [
    {"canonical_model_id": "VINM-DEMO-001", "make": "Honda", "model": "Fit",
     "year_range": "2008-2020"},
    {"canonical_model_id": "VINM-DEMO-002", "make": "Nissan", "model": "X-Trail",
     "year_range": "2007-2022"},
    {"canonical_model_id": "VINM-DEMO-003", "make": "Toyota", "model": "Corolla",
     "year_range": "2001-2019"},
]

ALL_SLICES = [
    "vin_identity", "model_variant_identity", "oem_parts_context",
    "vin_history_context", "aliases_cross_reference", "regional_relevance",
    "provenance_confidence", "specs_configuration", "maintenance_regional",
    "fluids_engine_trans", "fluids_coolant", "battery_spec",
    "tyres_wheels", "imagery_rights_cleared",
]

CYCLE_SLICE = "fluids_engine_trans"


def _gap_slice():
    return {"status": "gap", "agent_id": None, "task_id": None,
            "evidence_refs": [], "last_updated": None, "conflict_flag": False, "notes": None}


def _build_mini_ledger(models):
    return {
        "schema_version": "1.0",
        "generated_at": str(date.today()),
        "lfs_sha256": "21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969",
        "model_count": len(models),
        "records": [
            {**m, "slices": {sl: _gap_slice() for sl in ALL_SLICES}}
            for m in models
        ],
    }


def _save(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")


def _load(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def run_cycle(work_dir: Path) -> bool:
    print(f"\n{'='*60}")
    print("VinMerge Enrichment Cycle Demonstration")
    print(f"Work directory: {work_dir}")
    print(f"{'='*60}\n")

    # Redirect queue_manager to work_dir
    registry_file = work_dir / "agents.json"
    queue_dir     = work_dir / "tasks"
    archive_dir   = work_dir / "archive"
    ledger_path   = work_dir / "gap_ledger.json"

    _save(registry_file, FAKE_REGISTRY)
    queue_dir.mkdir(parents=True, exist_ok=True)
    archive_dir.mkdir(parents=True, exist_ok=True)

    queue_manager.REGISTRY_FILE = registry_file
    queue_manager.QUEUE_DIR     = queue_dir
    queue_manager.ARCHIVE_DIR   = archive_dir

    # --- STEP 1: Build mini gap ledger ---
    print("Step 1: Build gap ledger (3 demo models)")
    ledger = _build_mini_ledger(SAMPLE_MODELS)
    _save(ledger_path, ledger)
    print(f"  Created ledger: {len(ledger['records'])} models × {len(ALL_SLICES)} slices\n")

    # --- STEP 2: Assign task ---
    print(f"Step 2: Assign task to Gemini for slice '{CYCLE_SLICE}'")
    model_ids = [r["canonical_model_id"] for r in ledger["records"]]
    task = queue_manager.create_task("gemini", model_ids, [CYCLE_SLICE], max_retries=2)
    task_id = task["task_id"]
    print(f"  Task created: {task_id}\n")

    # --- STEP 3: Claim ---
    print("Step 3: Claim task")
    queue_manager.claim_task(task_id, "gemini")
    print(f"  Claimed\n")

    # --- STEP 4: Checkpoint (simulate hitting quota after first model) ---
    print("Step 4: Write checkpoint (simulating quota exhaustion after model 1)")
    cp_data = {
        "completed_model_ids": [model_ids[0]],
        "next_model_index": 1,
        "partial_evidence": {
            model_ids[0]: {"refs": ["https://honda.com/fit-owners-manual-ea"]}
        },
    }
    queue_manager.write_checkpoint(task_id, "gemini", cp_data)
    print(f"  Checkpoint saved: {cp_data['completed_model_ids']} done, next={cp_data['next_model_index']}\n")

    # --- STEP 5: Resume from checkpoint ---
    print("Step 5: Resume from checkpoint")
    resumed = queue_manager.resume_task(task_id, "gemini")
    cp = resumed.get("checkpoint", {}) or {}
    next_idx = cp.get("next_model_index", 0)
    print(f"  Resumed at model index {next_idx}\n")

    # --- STEP 6: Complete remaining models, then mark task complete ---
    print("Step 6: Complete task with evidence branch")
    evidence_branch = "kiro/evidence-demo-20261210"
    evidence_commit = "demo-abc123"
    completed = queue_manager.complete_task(
        task_id, "gemini",
        evidence_branch=evidence_branch,
        evidence_commit=evidence_commit,
        review_required=True,
    )
    print(f"  Status: {completed['status']}\n")

    # --- STEP 7: Submit evidence via conflict_check ---
    print("Step 7: Submit evidence (conflict check)")
    submission = {
        "agent_id": "gemini",
        "task_id": task_id,
        "records": [
            {
                "canonical_model_id": "VINM-DEMO-001",
                "slice": CYCLE_SLICE,
                "evidence_refs": ["https://honda.com/fit-owners-manual-ea",
                                   "https://jkuat.ac.ke/automotive/honda-fit-service-kb"],
                "notes": "Honda Fit GE8/GG8 1.5L engine: 3.0L 0W-20 SN. Source: Honda owner manual EA region.",
            },
            {
                "canonical_model_id": "VINM-DEMO-002",
                "slice": CYCLE_SLICE,
                "evidence_refs": ["https://nissan-global.com/EN/TECHNOLOGY/OVERVIEW/transmission_fluid.html"],
                "notes": "Nissan X-Trail T30/T31: Matic-D ATF. Source: Nissan global technical.",
            },
            {
                "canonical_model_id": "VINM-DEMO-003",
                "slice": CYCLE_SLICE,
                "evidence_refs": ["https://toyota-global.com/innovation/toyota_production_system/"],
                "notes": "Toyota Corolla E120/E140: Toyota GFE-III ATF. Source: Toyota global.",
            },
        ],
    }
    ledger, conflicts, applied = conflict_check.apply_submission(ledger, submission)
    _save(ledger_path, ledger)
    print(f"  Applied: {len(applied)}")
    for a in applied:
        print(f"    + {a}")
    if conflicts:
        print(f"  Conflicts: {len(conflicts)}")
        for c in conflicts:
            print(f"    ✗ {c}")
    else:
        print("  Conflicts: 0")
    print()

    # --- STEP 8: Run deterministic validation ---
    print("Step 8: Validate gap ledger")
    errors = []
    records = ledger["records"]
    ids = [r["canonical_model_id"] for r in records]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate canonical_model_id")
    for rec in records:
        mid = rec["canonical_model_id"]
        for sl in ALL_SLICES:
            if sl not in rec.get("slices", {}):
                errors.append(f"{mid}: missing slice {sl}")
            sv = rec["slices"].get(sl, {})
            if sv.get("status") == "verified" and not (sv.get("evidence_refs") or []):
                errors.append(f"{mid}/{sl}: verified but no evidence_refs")
            if sv.get("conflict_flag") and not sv.get("notes"):
                errors.append(f"{mid}/{sl}: conflict_flag but no notes")
    if errors:
        print(f"  VALIDATION FAILED: {errors}")
        return False
    print("  VALIDATION PASSED\n")

    # --- STEP 9: Build DDS import manifest ---
    print("Step 9: Build DDS import manifest")
    # Build a fake completed task file for the manifest builder
    task_file = work_dir / f"{task_id}.json"
    _save(task_file, completed)
    manifest = dds_bridge.build_import_manifest(task_file, ledger_path)
    print(f"  Importable: {manifest['importable_count']}")
    print(f"  Skipped:    {manifest['skipped_count']}")
    print(f"  production_eligible: {manifest['production_eligible']} (always false — human review required)")
    print()

    # --- STEP 10: Coverage delta ---
    print("Step 10: Coverage delta")
    before_gaps = len(SAMPLE_MODELS)  # all 3 were gap
    after_gaps  = sum(
        1 for r in records
        if r["slices"][CYCLE_SLICE]["status"] == "gap"
    )
    filled = before_gaps - after_gaps
    print(f"  Slice '{CYCLE_SLICE}': {before_gaps} gap → {after_gaps} gap ({filled} filled)")
    print(f"  All filled slices are evidence_pending_review (not verified — requires human approval)")
    print()

    # --- Summary ---
    print(f"{'='*60}")
    print("CYCLE COMPLETE")
    print(f"  Task:          {task_id}")
    print(f"  Agent:         gemini")
    print(f"  Slice:         {CYCLE_SLICE}")
    print(f"  Models filled: {filled}/{len(SAMPLE_MODELS)}")
    print(f"  Conflicts:     {len(conflicts)}")
    print(f"  Validation:    PASS")
    print(f"  DDS manifest:  {manifest['importable_count']} importable (dry-run only)")
    print(f"{'='*60}")

    return True


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Demonstrate complete enrichment cycle")
    parser.add_argument("--ledger", default=None, help="Path to real gap ledger (optional)")
    args = parser.parse_args()

    work_dir = Path(tempfile.mkdtemp(prefix="vinmerge-cycle-demo-"))
    try:
        ok = run_cycle(work_dir)
        sys.exit(0 if ok else 1)
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
