"""Tests for the DDS integration bridge. No network, no real webhook calls."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "orchestration" / "dds_integration"))
from dds_bridge import build_import_manifest, trigger_dds_command  # noqa: E402

SAMPLE_TASK = {
    "task_id": "task-gemini-20261210T073000Z-abc123",
    "status": "completed",
    "agent_id": "gemini",
    "model_ids": ["VINM-001", "VINM-002", "VINM-003"],
    "slices": ["fluids_engine_trans"],
    "evidence_branch": "kiro/evidence-001",
    "evidence_commit": "abc123",
}

SAMPLE_LEDGER = {
    "schema_version": "1.0",
    "generated_at": "2026-12-10",
    "lfs_sha256": "21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969",
    "model_count": 3,
    "records": [
        {
            "canonical_model_id": "VINM-001",
            "make": "Honda", "model": "Fit",
            "slices": {
                "fluids_engine_trans": {
                    "status": "evidence_pending_review",
                    "agent_id": "gemini",
                    "evidence_refs": ["https://honda.com/fit-manual"],
                    "conflict_flag": False,
                }
            },
        },
        {
            "canonical_model_id": "VINM-002",
            "make": "Nissan", "model": "X-Trail",
            "slices": {
                "fluids_engine_trans": {
                    "status": "evidence_pending_review",
                    "agent_id": "gemini",
                    "evidence_refs": ["https://nissan.com/xtail"],
                    "conflict_flag": True,  # conflicted — should be skipped
                }
            },
        },
        {
            "canonical_model_id": "VINM-003",
            "make": "Toyota", "model": "Corolla",
            "slices": {
                "fluids_engine_trans": {
                    "status": "gap",  # still a gap — should be skipped
                    "agent_id": None,
                    "evidence_refs": [],
                    "conflict_flag": False,
                }
            },
        },
    ],
}


@pytest.fixture()
def task_file(tmp_path):
    p = tmp_path / "task.json"
    p.write_text(json.dumps(SAMPLE_TASK), encoding="utf-8")
    return p


@pytest.fixture()
def ledger_file(tmp_path):
    p = tmp_path / "gap_ledger.json"
    p.write_text(json.dumps(SAMPLE_LEDGER), encoding="utf-8")
    return p


def test_build_manifest_importable(task_file, ledger_file):
    manifest = build_import_manifest(task_file, ledger_file)
    assert manifest["importable_count"] == 1
    assert manifest["records"][0]["canonical_model_id"] == "VINM-001"
    assert manifest["production_eligible"] is False


def test_build_manifest_skips_conflict(task_file, ledger_file):
    manifest = build_import_manifest(task_file, ledger_file)
    skipped_ids = [s["canonical_model_id"] for s in manifest["skipped"]]
    assert "VINM-002" in skipped_ids
    conflict_skip = next(s for s in manifest["skipped"] if s["canonical_model_id"] == "VINM-002")
    assert conflict_skip["reason"] == "conflict_unresolved"


def test_build_manifest_skips_gap(task_file, ledger_file):
    manifest = build_import_manifest(task_file, ledger_file)
    skipped_ids = [s["canonical_model_id"] for s in manifest["skipped"]]
    assert "VINM-003" in skipped_ids


def test_build_manifest_non_completed_task_raises(tmp_path, ledger_file):
    bad_task = dict(SAMPLE_TASK, status="in_progress")
    p = tmp_path / "bad_task.json"
    p.write_text(json.dumps(bad_task), encoding="utf-8")
    with pytest.raises(ValueError, match="in_progress"):
        build_import_manifest(p, ledger_file)


def test_trigger_dry_run_does_not_call_network():
    result = trigger_dds_command("cmd-123", "fake-token", {"manifest": "/tmp/x.json"}, dry_run=True)
    assert result["dry_run"] is True
    assert result["command_id"] == "cmd-123"
