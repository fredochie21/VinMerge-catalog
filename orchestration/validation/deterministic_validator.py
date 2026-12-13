"""
deterministic_validator.py
===========================
Schema and evidence validation with NO AI dependency.
Called from CI on every push.

Validates:
  1. Task queue JSON files against queue_schema.json
  2. Gap ledger JSON against gap_ledger_schema.json
  3. Evidence records: no fabricated/unverified facts promoted to verified
  4. Agent registry sanity
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    import jsonschema
    _HAS_JSONSCHEMA = True
except ImportError:
    _HAS_JSONSCHEMA = False

ROOT = Path(__file__).parent.parent.parent
TASK_QUEUE_MODULE = ROOT / "orchestration" / "task_queue"
if str(TASK_QUEUE_MODULE.resolve()) not in sys.path:
    sys.path.insert(0, str(TASK_QUEUE_MODULE.resolve()))
from assignment_guard import assignment_errors
QUEUE_SCHEMA = ROOT / "orchestration" / "task_queue" / "queue_schema.json"
LEDGER_SCHEMA = ROOT / "orchestration" / "ledger" / "gap_ledger_schema.json"
LEDGER_FILE = ROOT / "orchestration" / "ledger" / "gap_ledger.json"
QUEUE_DIR = ROOT / "orchestration" / "task_queue" / "tasks"
REGISTRY = ROOT / "orchestration" / "agent_registry" / "agents.json"


def _load(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _validate_schema(instance: dict, schema: dict, label: str) -> list[str]:
    errors = []
    if not _HAS_JSONSCHEMA:
        # Minimal manual checks when jsonschema is unavailable
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{label}: missing required field {key!r}")
        return errors
    validator = jsonschema.Draft7Validator(schema)
    for err in validator.iter_errors(instance):
        errors.append(f"{label}: {err.message} at {list(err.absolute_path)}")
    return errors


def validate_registry() -> list[str]:
    errors: list[str] = []
    if not REGISTRY.exists():
        return [f"agents.json not found at {REGISTRY}"]
    data = _load(REGISTRY)
    agents = data.get("agents", [])
    ids = [a.get("id") for a in agents]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate agent IDs in agents.json")
    for a in agents:
        if not a.get("id"):
            errors.append("Agent record missing 'id'")
        if a.get("free_tier_verified") and a.get("status") not in (
            "active", "connected", "credit_gated",
            "pending_verification", "pending_activation_verification"
        ):
            errors.append(
                f"Agent {a['id']!r}: free_tier_verified=true but status={a['status']!r}"
            )
    return errors


def validate_task_files() -> list[str]:
    errors: list[str] = []
    if not QUEUE_DIR.exists():
        return []
    if not QUEUE_SCHEMA.exists():
        return [f"queue_schema.json not found at {QUEUE_SCHEMA}"]
    schema = _load(QUEUE_SCHEMA)
    tasks = []
    for p in sorted(QUEUE_DIR.glob("task-*.json")):
        try:
            task = _load(p)
        except Exception as exc:
            errors.append(f"{p.name}: JSON parse error: {exc}")
            continue
        if not isinstance(task, dict):
            errors.append(f"{p.name}: task must be an object")
            continue
        tasks.append(task)
        if task.get("task_id") != p.stem:
            errors.append(f"{p.name}: task_id does not match filename")
        errs = _validate_schema(task, schema, p.name)
        errors.extend(errs)
        # Safety rule: completed tasks must have evidence_branch set
        if task.get("status") == "completed" and not task.get("evidence_branch"):
            errors.append(f"{p.name}: completed task has no evidence_branch")
    try:
        ledger = _load(LEDGER_FILE) if LEDGER_FILE.exists() else None
        errors.extend(assignment_errors(tasks, ledger))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        errors.append(f"Could not validate assignment scopes: {exc}")
    return errors


def validate_ledger() -> list[str]:
    errors: list[str] = []
    if not LEDGER_FILE.exists():
        # Ledger may not exist yet on first run — not an error
        return []
    if not LEDGER_SCHEMA.exists():
        return [f"gap_ledger_schema.json not found at {LEDGER_SCHEMA}"]

    schema = _load(LEDGER_SCHEMA)
    ledger = _load(LEDGER_FILE)

    errs = _validate_schema(ledger, schema, "gap_ledger.json")
    errors.extend(errs)

    ids = [r.get("canonical_model_id") for r in ledger.get("records", [])]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate canonical model IDs in gap ledger")

    # Rule: no slice may be 'verified' without at least one evidence_ref
    for rec in ledger.get("records", []):
        mid = rec.get("canonical_model_id", "unknown")
        for sl_name, sl_data in rec.get("slices", {}).items():
            if sl_data.get("status") == "verified":
                refs = sl_data.get("evidence_refs") or []
                if not refs:
                    errors.append(
                        f"{mid}/{sl_name}: status=verified but evidence_refs is empty"
                    )
            if sl_data.get("conflict_flag"):
                # Conflicts must be noted
                if not sl_data.get("notes"):
                    errors.append(
                        f"{mid}/{sl_name}: conflict_flag=true but no notes explaining it"
                    )
    return errors


def main() -> int:
    all_errors: list[str] = []

    print("Validating agent registry...")
    all_errors.extend(validate_registry())

    print("Validating task queue files...")
    all_errors.extend(validate_task_files())

    print("Validating gap ledger...")
    all_errors.extend(validate_ledger())

    if all_errors:
        print(f"\n{'='*60}")
        print(f"VALIDATION FAILED — {len(all_errors)} error(s):")
        for e in all_errors:
            print(f"  ✗ {e}")
        return 1

    print(f"\n{'='*60}")
    print("VALIDATION PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
