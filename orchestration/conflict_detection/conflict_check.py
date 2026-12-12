"""
conflict_check.py
=================
Detect when two agents submit different evidence for the same model+slice.

A conflict is flagged when:
  - A slice already has evidence_refs (from any agent)
  - A new submission provides different evidence_refs for the same slice
  - The normalised content hashes differ

Conflicts are recorded in the ledger with conflict_flag=True and notes.
They must be resolved by independent human review before the slice
can be promoted to 'verified'.

Usage:
    python orchestration/conflict_detection/conflict_check.py \
        --ledger orchestration/ledger/gap_ledger.json \
        --submission path/to/submission.json

Submission JSON format:
{
  "agent_id": "gemini",
  "task_id": "task-gemini-20261210T073000Z",
  "records": [
    {
      "canonical_model_id": "VINM-00042",
      "slice": "fluids_engine_trans",
      "evidence_refs": ["https://...source1", "https://...source2"],
      "notes": "optional note"
    }
  ]
}
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

LEDGER_PATH = Path("orchestration/ledger/gap_ledger.json")


def _load(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _save(path: Path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def _hash_refs(refs: list[str]) -> str:
    """Stable hash of a sorted, normalised list of evidence refs."""
    normalised = sorted(set(r.strip() for r in refs if r.strip()))
    return hashlib.sha256(json.dumps(normalised).encode()).hexdigest()[:16]


def apply_submission(ledger: dict, submission: dict) -> tuple[dict, list[str], list[str]]:
    """
    Apply a submission to the ledger.
    Returns (updated_ledger, conflicts, applied).
    """
    agent_id = submission.get("agent_id", "unknown")
    task_id = submission.get("task_id")
    conflicts: list[str] = []
    applied: list[str] = []

    # Build index for fast lookup
    index: dict[str, dict] = {}
    for rec in ledger.get("records", []):
        index[rec["canonical_model_id"]] = rec

    from datetime import date
    today = str(date.today())

    for item in submission.get("records", []):
        mid = item.get("canonical_model_id")
        slice_name = item.get("slice")
        new_refs = item.get("evidence_refs", [])
        notes = item.get("notes")

        if not isinstance(new_refs, list) or not new_refs or not all(isinstance(r, str) and r.strip() for r in new_refs):
            conflicts.append(f"{mid}/{slice_name}: nonempty evidence references required")
            continue

        if not mid or not slice_name:
            conflicts.append(f"Submission record missing canonical_model_id or slice: {item}")
            continue

        if mid not in index:
            conflicts.append(f"Model {mid!r} not found in ledger")
            continue

        rec = index[mid]
        slices = rec.get("slices", {})
        if slice_name not in slices:
            conflicts.append(f"{mid}/{slice_name}: slice not in ledger schema")
            continue

        existing = slices[slice_name]
        existing_refs = existing.get("evidence_refs") or []
        new_hash = _hash_refs(new_refs)

        # A prior conflict is released only by independent adjudication, never
        # by replaying matching refs or writing a different status.
        if existing.get("conflict_flag"):
            conflicts.append(f"{mid}/{slice_name}: existing unresolved conflict; review required")
            continue

        if existing_refs and existing.get("status") in (
            "evidence_pending_review", "verified"
        ):
            existing_hash = _hash_refs(existing_refs)
            if new_hash == existing_hash:
                # Idempotent evidence replay: preserve owner, status and notes.
                applied.append(f"{mid}/{slice_name}")
                continue
            if new_hash != existing_hash:
                # Conflict: different evidence from a different agent
                existing["conflict_flag"] = True
                prior_notes = existing.get("notes") or ""
                existing["notes"] = prior_notes + ("\n" if prior_notes else "") + (
                    f"CONFLICT: existing evidence from {existing.get('agent_id')!r} "
                    f"(hash={existing_hash}) differs from new submission by {agent_id!r} "
                    f"(hash={new_hash}). Human review required before verification."
                )
                conflicts.append(
                    f"{mid}/{slice_name}: evidence conflict between "
                    f"{existing.get('agent_id')!r} and {agent_id!r}"
                )
                continue  # Do NOT overwrite — human must resolve

        if existing.get("status") == "verified":
            conflicts.append(f"{mid}/{slice_name}: verified slice is protected; independent review required")
            continue

        # No conflict: apply submission
        existing["status"] = "evidence_pending_review"
        existing["agent_id"] = agent_id
        existing["task_id"] = task_id
        existing["evidence_refs"] = new_refs
        existing["last_updated"] = today
        existing["conflict_flag"] = False
        if notes:
            existing["notes"] = notes
        applied.append(f"{mid}/{slice_name}")

    return ledger, conflicts, applied


def main():
    parser = argparse.ArgumentParser(description="Apply an evidence submission to the gap ledger")
    parser.add_argument("--ledger", default=str(LEDGER_PATH))
    parser.add_argument("--submission", required=True, help="Path to submission JSON")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ledger_path = Path(args.ledger)
    submission_path = Path(args.submission)

    if not ledger_path.exists():
        print(f"ERROR: ledger not found at {ledger_path}", file=sys.stderr)
        sys.exit(1)
    if not submission_path.exists():
        print(f"ERROR: submission not found at {submission_path}", file=sys.stderr)
        sys.exit(1)

    ledger = _load(ledger_path)
    submission = _load(submission_path)

    ledger, conflicts, applied = apply_submission(ledger, submission)

    print(f"Applied:   {len(applied)}")
    for a in applied:
        print(f"  + {a}")

    if conflicts:
        print(f"\nConflicts: {len(conflicts)}")
        for c in conflicts:
            print(f"  ✗ {c}")

    if not args.dry_run:
        _save(ledger_path, ledger)
        print(f"\nLedger updated at {ledger_path}")
    else:
        print("\n[dry-run] Ledger not written.")

    if conflicts:
        sys.exit(2)  # Exit 2 = conflicts found, not a hard failure


if __name__ == "__main__":
    main()
