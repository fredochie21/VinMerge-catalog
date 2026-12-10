"""Tests for the task queue manager. No external dependencies, no network calls."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

# Point queue_manager at a temp directory so tests don't touch the real queue
FAKE_REGISTRY = {
    "schema_version": "1.0",
    "updated_at": "2026-12-10",
    "agents": [
        {
            "id": "gemini",
            "display_name": "Gemini",
            "capabilities": ["ai_research"],
            "execution_mode": "github_actions",
            "free_tier_verified": True,
            "quota_model": "per_day_request_limit",
            "cooldown_seconds": 10,
            "max_retries": 2,
            "status": "active",
            "notes": "",
        },
        {
            "id": "credit_agent",
            "display_name": "Credit-gated Agent",
            "capabilities": [],
            "execution_mode": "github_actions",
            "free_tier_verified": False,
            "quota_model": "credit_gated",
            "status": "credit_gated",
            "notes": "",
        },
    ],
}


@pytest.fixture()
def queue_env(tmp_path, monkeypatch):
    """Redirect queue_manager I/O to tmp_path."""
    registry_file = tmp_path / "agents.json"
    registry_file.write_text(json.dumps(FAKE_REGISTRY), encoding="utf-8")

    queue_dir = tmp_path / "tasks"
    archive_dir = tmp_path / "archive"
    queue_dir.mkdir()
    archive_dir.mkdir()

    # Import after monkeypatching paths
    sys.path.insert(0, str(Path(__file__).parent.parent / "orchestration" / "task_queue"))
    import queue_manager as qm

    monkeypatch.setattr(qm, "QUEUE_DIR", queue_dir)
    monkeypatch.setattr(qm, "ARCHIVE_DIR", archive_dir)
    monkeypatch.setattr(qm, "REGISTRY_FILE", registry_file)

    return qm, queue_dir, archive_dir


def test_create_task(queue_env):
    qm, queue_dir, _ = queue_env
    task = qm.create_task("gemini", ["VINM-001", "VINM-002"], ["fluids_engine_trans"])
    assert task["status"] == "queued"
    assert task["agent_id"] == "gemini"
    assert len(task["model_ids"]) == 2
    assert (queue_dir / f"{task['task_id']}.json").exists()


def test_create_task_credit_gated_raises(queue_env):
    qm, _, _ = queue_env
    with pytest.raises(RuntimeError, match="credit-gated"):
        qm.create_task("credit_agent", ["VINM-001"], ["fluids_engine_trans"])


def test_create_task_unknown_agent_raises(queue_env):
    qm, _, _ = queue_env
    with pytest.raises(ValueError, match="Unknown agent_id"):
        qm.create_task("nonexistent", ["VINM-001"], ["fluids_engine_trans"])


def test_claim_task(queue_env):
    qm, _, _ = queue_env
    task = qm.create_task("gemini", ["VINM-001"], ["vin_identity"])
    claimed = qm.claim_task(task["task_id"], "gemini")
    assert claimed["status"] == "claimed"
    assert claimed["claimed_at"] is not None


def test_claim_idempotent(queue_env):
    qm, _, _ = queue_env
    task = qm.create_task("gemini", ["VINM-001"], ["vin_identity"])
    qm.claim_task(task["task_id"], "gemini")
    claimed2 = qm.claim_task(task["task_id"], "gemini")
    assert claimed2["status"] == "claimed"


def test_claim_wrong_agent_raises(queue_env):
    qm, _, _ = queue_env
    task = qm.create_task("gemini", ["VINM-001"], ["vin_identity"])
    with pytest.raises(RuntimeError):
        qm.claim_task(task["task_id"], "other_agent")


def test_checkpoint_and_resume(queue_env):
    qm, _, _ = queue_env
    task = qm.create_task("gemini", ["VINM-001", "VINM-002"], ["vin_identity"])
    qm.claim_task(task["task_id"], "gemini")

    cp_data = {"completed_model_ids": ["VINM-001"], "next_model_index": 1, "partial_evidence": {}}
    checkpointed = qm.write_checkpoint(task["task_id"], "gemini", cp_data)
    assert checkpointed["status"] == "checkpoint"
    assert checkpointed["checkpoint"]["next_model_index"] == 1

    resumed = qm.resume_task(task["task_id"], "gemini")
    assert resumed["status"] == "in_progress"


def test_complete_task_archives(queue_env):
    qm, queue_dir, archive_dir = queue_env
    task = qm.create_task("gemini", ["VINM-001"], ["vin_identity"])
    qm.claim_task(task["task_id"], "gemini")
    completed = qm.complete_task(
        task["task_id"], "gemini",
        evidence_branch="kiro/evidence-001",
        evidence_commit="abc123",
    )
    assert completed["status"] == "completed"
    assert not (queue_dir / f"{task['task_id']}.json").exists()
    assert (archive_dir / f"{task['task_id']}.json").exists()


def test_fail_task_retries(queue_env):
    qm, queue_dir, archive_dir = queue_env
    task = qm.create_task("gemini", ["VINM-001"], ["vin_identity"], max_retries=2)
    qm.claim_task(task["task_id"], "gemini")

    # First failure — back to queued
    t1 = qm.fail_task(task["task_id"], "gemini", "timeout")
    assert t1["status"] == "queued"
    assert t1["retry_count"] == 1

    # Need to re-claim before failing again
    qm.claim_task(task["task_id"], "gemini")
    t2 = qm.fail_task(task["task_id"], "gemini", "quota exhausted")
    assert t2["status"] == "cancelled"
    # Archived
    assert (archive_dir / f"{task['task_id']}.json").exists()


def test_list_tasks(queue_env):
    qm, _, _ = queue_env
    t1 = qm.create_task("gemini", ["VINM-001"], ["vin_identity"])
    t2 = qm.create_task("gemini", ["VINM-002"], ["vin_identity"])
    tasks = qm.list_tasks()
    ids = [t["task_id"] for t in tasks]
    assert t1["task_id"] in ids
    assert t2["task_id"] in ids


def test_next_assignable(queue_env):
    qm, _, _ = queue_env
    task = qm.create_task("gemini", ["VINM-001"], ["vin_identity"])
    found = qm.next_assignable("gemini")
    assert found is not None
    assert found["task_id"] == task["task_id"]
