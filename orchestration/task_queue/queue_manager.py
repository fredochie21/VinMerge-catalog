"""
VinMerge Task Queue Manager
============================
Claim, checkpoint, retire and reassign enrichment tasks.
Designed to run inside GitHub Actions or locally; no external dependencies.

Task files live at: orchestration/task_queue/tasks/<task_id>.json
Completed tasks:    orchestration/task_queue/archive/<task_id>.json
"""

from __future__ import annotations

import json
import os
import sys
import hashlib
import argparse
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Also support direct CLI and importlib-based demo execution.
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from assignment_guard import assert_disjoint_assignments

QUEUE_DIR = Path(__file__).parent / "tasks"
ARCHIVE_DIR = Path(__file__).parent / "archive"
REGISTRY_FILE = Path(__file__).parent.parent / "agent_registry" / "agents.json"

TERMINAL_STATUSES = {"completed", "cancelled"}
MAX_RETRIES_DEFAULT = 3


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def _task_path(task_id: str) -> Path:
    return QUEUE_DIR / f"{task_id}.json"


def _archive_path(task_id: str) -> Path:
    return ARCHIVE_DIR / f"{task_id}.json"


def _make_task_id(agent_id: str) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    uid = uuid.uuid4().hex[:6]
    return f"task-{agent_id}-{ts}-{uid}"


def _load_agent_registry() -> dict[str, dict]:
    if not REGISTRY_FILE.exists():
        return {}
    data = _load_json(REGISTRY_FILE)
    return {a["id"]: a for a in data.get("agents", [])}


# ---------------------------------------------------------------------------
# Queue operations
# ---------------------------------------------------------------------------

def create_task(
    agent_id: str,
    model_ids: list[str],
    slices: list[str],
    max_retries: int = MAX_RETRIES_DEFAULT,
) -> dict:
    """Create a new queued task. Returns the task record."""
    agents = _load_agent_registry()
    if agent_id not in agents:
        raise ValueError(f"Unknown agent_id: {agent_id!r}. Register it in agents.json first.")

    agent = agents[agent_id]
    if agent.get("status") == "credit_gated":
        raise RuntimeError(f"Agent {agent_id!r} is credit-gated. Manual authorisation required.")
    if agent.get("status") not in {"active", "connected"}:
        raise RuntimeError(
            f"Agent {agent_id!r} has status {agent['status']!r}. Only active/connected agents may be assigned tasks."
        )

    task_id = _make_task_id(agent_id)
    task: dict = {
        "task_id": task_id,
        "status": "queued",
        "agent_id": agent_id,
        "model_ids": model_ids,
        "slices": slices,
        "created_at": _now_iso(),
        "claimed_at": None,
        "checkpoint_at": None,
        "completed_at": None,
        "retry_count": 0,
        "max_retries": max_retries,
        "cooldown_until": None,
        "checkpoint": None,
        "evidence_branch": None,
        "evidence_commit": None,
        "review_required": False,
        "failure_reason": None,
        "output_artifact": None,
    }

    path = _task_path(task_id)
    if path.exists():
        raise FileExistsError(f"Task file already exists: {path}")

    assert_disjoint_assignments([*list_tasks(), task])
    _save_json(path, task)
    print(f"[queue_manager] Created task {task_id} for agent={agent_id}, {len(model_ids)} models, slices={slices}")
    return task


def claim_task(task_id: str, agent_id: str) -> dict:
    """Move a queued task to claimed. Idempotent if already claimed by same agent."""
    path = _task_path(task_id)
    if not path.exists():
        raise FileNotFoundError(f"Task not found: {task_id}")

    task = _load_json(path)
    assert_disjoint_assignments(list_tasks())

    if task["status"] == "claimed" and task["agent_id"] == agent_id:
        return task  # idempotent

    if task["status"] not in {"queued"}:
        raise RuntimeError(
            f"Cannot claim task {task_id!r}: current status is {task['status']!r}"
        )
    if task["agent_id"] != agent_id:
        raise RuntimeError(
            f"Task {task_id!r} belongs to agent {task['agent_id']!r}, not {agent_id!r}"
        )

    task["status"] = "claimed"
    task["claimed_at"] = _now_iso()
    _save_json(path, task)
    print(f"[queue_manager] Claimed task {task_id} by agent={agent_id}")
    return task


def write_checkpoint(task_id: str, agent_id: str, checkpoint_data: dict) -> dict:
    """
    Save progress before an agent exhausts its quota.
    checkpoint_data should include completed_model_ids, next_model_index,
    and any partial_evidence dict.
    """
    path = _task_path(task_id)
    if not path.exists():
        raise FileNotFoundError(f"Task not found: {task_id}")

    task = _load_json(path)
    if task["agent_id"] != agent_id:
        raise RuntimeError(f"Agent mismatch: task owns agent {task['agent_id']!r}")
    if task["status"] in TERMINAL_STATUSES:
        raise RuntimeError(f"Cannot checkpoint terminal task {task_id!r}")

    task["status"] = "checkpoint"
    task["checkpoint_at"] = _now_iso()
    task["checkpoint"] = checkpoint_data
    _save_json(path, task)
    print(f"[queue_manager] Checkpoint written for task {task_id}")
    return task


def resume_task(task_id: str, agent_id: str) -> dict:
    """Move a checkpointed task back to in_progress. Returns checkpoint data."""
    path = _task_path(task_id)
    if not path.exists():
        raise FileNotFoundError(f"Task not found: {task_id}")

    task = _load_json(path)
    if task["agent_id"] != agent_id:
        raise RuntimeError(f"Agent mismatch")
    assert_disjoint_assignments(list_tasks())
    if task["status"] != "checkpoint":
        raise RuntimeError(
            f"Task {task_id!r} is not checkpointed (status={task['status']!r})"
        )

    task["status"] = "in_progress"
    _save_json(path, task)
    print(f"[queue_manager] Resumed task {task_id} from checkpoint")
    return task


def complete_task(
    task_id: str,
    agent_id: str,
    evidence_branch: str,
    evidence_commit: str,
    output_artifact: Optional[str] = None,
    review_required: bool = False,
) -> dict:
    """Mark a task complete with evidence pointers."""
    path = _task_path(task_id)
    if not path.exists():
        raise FileNotFoundError(f"Task not found: {task_id}")

    task = _load_json(path)
    if task["agent_id"] != agent_id:
        raise RuntimeError(f"Agent mismatch")
    if task["status"] in TERMINAL_STATUSES:
        return task  # idempotent

    task["status"] = "awaiting_review" if review_required else "completed"
    task["completed_at"] = _now_iso()
    task["evidence_branch"] = evidence_branch
    task["evidence_commit"] = evidence_commit
    task["output_artifact"] = output_artifact
    task["review_required"] = review_required
    task["checkpoint"] = None  # clear checkpoint on success

    _save_json(path, task)

    if task["status"] == "completed":
        _archive_task(task_id, task)

    print(f"[queue_manager] Task {task_id} -> {task['status']}")
    return task


def fail_task(task_id: str, agent_id: str, reason: str) -> dict:
    """
    Record a failure. Increments retry_count.
    If retries exhausted, marks cancelled; otherwise back to queued for reassignment.
    """
    path = _task_path(task_id)
    if not path.exists():
        raise FileNotFoundError(f"Task not found: {task_id}")

    task = _load_json(path)
    if task["agent_id"] != agent_id:
        raise RuntimeError(f"Agent mismatch")
    if task["status"] in TERMINAL_STATUSES:
        return task

    task["retry_count"] = task.get("retry_count", 0) + 1
    task["failure_reason"] = reason

    agents = _load_agent_registry()
    agent = agents.get(agent_id, {})
    cooldown = agent.get("cooldown_seconds", 0)
    if cooldown:
        from datetime import timedelta
        task["cooldown_until"] = (
            datetime.now(timezone.utc) + timedelta(seconds=cooldown)
        ).strftime("%Y-%m-%dT%H:%M:%SZ")

    if task["retry_count"] >= task.get("max_retries", MAX_RETRIES_DEFAULT):
        task["status"] = "cancelled"
        _archive_task(task_id, task)
        print(f"[queue_manager] Task {task_id} cancelled after {task['retry_count']} failures: {reason}")
    else:
        task["status"] = "queued"
        print(
            f"[queue_manager] Task {task_id} failed (attempt {task['retry_count']}), "
            f"requeued. Reason: {reason}"
        )

    _save_json(path, task)
    return task


def _archive_task(task_id: str, task: dict) -> None:
    src = _task_path(task_id)
    dst = _archive_path(task_id)
    _save_json(dst, task)
    if src.exists():
        src.unlink()


def list_tasks(status_filter: Optional[str] = None) -> list[dict]:
    """Return all active tasks, optionally filtered by status."""
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    tasks = []
    for p in sorted(QUEUE_DIR.glob("task-*.json")):
        try:
            t = _load_json(p)
            if status_filter is None or t.get("status") == status_filter:
                tasks.append(t)
        except Exception as exc:
            raise RuntimeError(f"Cannot safely read task queue file {p.name}: {exc}") from exc
    return tasks


def next_assignable(agent_id: str) -> Optional[dict]:
    """Return the next queued task for this agent that is past its cooldown."""
    now = datetime.now(timezone.utc)
    tasks = list_tasks()
    assert_disjoint_assignments(tasks)
    for t in tasks:
        if t.get("status") != "queued":
            continue
        if t["agent_id"] != agent_id:
            continue
        cu = t.get("cooldown_until")
        if cu:
            from datetime import datetime as dt
            cooldown_dt = dt.strptime(cu, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            if now < cooldown_dt:
                continue
        return t
    return None


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _cli():
    parser = argparse.ArgumentParser(description="VinMerge Task Queue Manager")
    sub = parser.add_subparsers(dest="command")

    p_list = sub.add_parser("list", help="List active tasks")
    p_list.add_argument("--status", default=None)

    p_create = sub.add_parser("create", help="Create a new task")
    p_create.add_argument("--agent", required=True)
    p_create.add_argument("--models", required=True, help="Comma-separated canonical_model_ids")
    p_create.add_argument("--slices", required=True, help="Comma-separated slice names")
    p_create.add_argument("--max-retries", type=int, default=MAX_RETRIES_DEFAULT)

    p_claim = sub.add_parser("claim", help="Claim a task")
    p_claim.add_argument("--task-id", required=True)
    p_claim.add_argument("--agent", required=True)

    p_cp = sub.add_parser("checkpoint", help="Write a checkpoint")
    p_cp.add_argument("--task-id", required=True)
    p_cp.add_argument("--agent", required=True)
    p_cp.add_argument("--completed-models", default="", help="Comma-separated completed model IDs")
    p_cp.add_argument("--next-index", type=int, default=0)

    p_complete = sub.add_parser("complete", help="Mark task complete")
    p_complete.add_argument("--task-id", required=True)
    p_complete.add_argument("--agent", required=True)
    p_complete.add_argument("--branch", required=True)
    p_complete.add_argument("--commit", required=True)
    p_complete.add_argument("--review", action="store_true")

    p_fail = sub.add_parser("fail", help="Mark task failed")
    p_fail.add_argument("--task-id", required=True)
    p_fail.add_argument("--agent", required=True)
    p_fail.add_argument("--reason", required=True)

    args = parser.parse_args()

    if args.command == "list":
        tasks = list_tasks(args.status)
        print(json.dumps(tasks, indent=2))

    elif args.command == "create":
        create_task(
            args.agent,
            [m.strip() for m in args.models.split(",") if m.strip()],
            [s.strip() for s in args.slices.split(",") if s.strip()],
            args.max_retries,
        )

    elif args.command == "claim":
        claim_task(args.task_id, args.agent)

    elif args.command == "checkpoint":
        write_checkpoint(
            args.task_id, args.agent,
            {
                "completed_model_ids": [m for m in args.completed_models.split(",") if m.strip()],
                "next_model_index": args.next_index,
                "partial_evidence": {},
            },
        )

    elif args.command == "complete":
        complete_task(args.task_id, args.agent, args.branch, args.commit,
                      review_required=args.review)

    elif args.command == "fail":
        fail_task(args.task_id, args.agent, args.reason)

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    _cli()
