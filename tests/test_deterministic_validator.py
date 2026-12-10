"""Tests for the deterministic validator. No network, no AI."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    str(Path(__file__).parent.parent / "orchestration" / "validation"),
)
sys.path.insert(
    0,
    str(Path(__file__).parent.parent / "orchestration" / "task_queue"),
)

from deterministic_validator import (  # noqa: E402
    validate_registry,
    validate_task_files,
    validate_ledger,
    REGISTRY,
    QUEUE_DIR,
    LEDGER_FILE,
    LEDGER_SCHEMA,
    QUEUE_SCHEMA,
)
import deterministic_validator as dv


@pytest.fixture(autouse=True)
def redirect_paths(tmp_path, monkeypatch):
    registry = tmp_path / "agents.json"
    queue_dir = tmp_path / "tasks"
    queue_dir.mkdir()
    ledger_file = tmp_path / "gap_ledger.json"
    ledger_schema = tmp_path / "gap_ledger_schema.json"
    queue_schema = tmp_path / "queue_schema.json"

    monkeypatch.setattr(dv, "REGISTRY", registry)
    monkeypatch.setattr(dv, "QUEUE_DIR", queue_dir)
    monkeypatch.setattr(dv, "LEDGER_FILE", ledger_file)
    monkeypatch.setattr(dv, "LEDGER_SCHEMA", ledger_schema)
    monkeypatch.setattr(dv, "QUEUE_SCHEMA", queue_schema)

    return {
        "registry": registry,
        "queue_dir": queue_dir,
        "ledger_file": ledger_file,
        "ledger_schema": ledger_schema,
        "queue_schema": queue_schema,
    }


def _write_json(path: Path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def test_registry_valid(redirect_paths):
    _write_json(redirect_paths["registry"], {
        "schema_version": "1.0",
        "agents": [
            {"id": "gemini", "status": "active", "free_tier_verified": True,
             "execution_mode": "github_actions"},
        ],
    })
    errors = validate_registry()
    assert errors == []


def test_registry_duplicate_ids(redirect_paths):
    _write_json(redirect_paths["registry"], {
        "schema_version": "1.0",
        "agents": [
            {"id": "gemini", "status": "active", "free_tier_verified": True,
             "execution_mode": "github_actions"},
            {"id": "gemini", "status": "active", "free_tier_verified": True,
             "execution_mode": "github_actions"},
        ],
    })
    errors = validate_registry()
    assert any("Duplicate" in e for e in errors)


def test_registry_missing_file(redirect_paths):
    # File doesn't exist
    errors = validate_registry()
    assert any("not found" in e for e in errors)


def test_no_task_files(redirect_paths):
    # Empty queue dir with schema present = no errors
    _write_json(redirect_paths["queue_schema"], {
        "type": "object",
        "required": ["task_id", "status", "agent_id"],
        "properties": {
            "task_id": {"type": "string"},
            "status": {"type": "string"},
            "agent_id": {"type": "string"},
        },
    })
    errors = validate_task_files()
    assert errors == []


def test_task_file_missing_required_field(redirect_paths):
    _write_json(redirect_paths["queue_schema"], {
        "type": "object",
        "required": ["task_id", "status", "agent_id"],
        "properties": {
            "task_id": {"type": "string"},
            "status": {"type": "string"},
            "agent_id": {"type": "string"},
        },
    })
    task_path = redirect_paths["queue_dir"] / "task-gemini-20261210T073000Z.json"
    _write_json(task_path, {"task_id": "task-gemini-20261210T073000Z", "status": "queued"})
    errors = validate_task_files()
    # jsonschema will catch missing agent_id; without jsonschema the minimal check catches it
    assert len(errors) >= 1


def test_ledger_verified_without_evidence(redirect_paths):
    _write_json(redirect_paths["ledger_schema"], {
        "type": "object",
        "required": ["schema_version", "generated_at", "lfs_sha256", "model_count", "records"],
        "properties": {
            "schema_version": {"type": "string"},
            "generated_at": {"type": "string"},
            "lfs_sha256": {"type": "string"},
            "model_count": {"type": "integer"},
            "records": {"type": "array"},
        },
    })
    _write_json(redirect_paths["ledger_file"], {
        "schema_version": "1.0",
        "generated_at": "2026-12-10",
        "lfs_sha256": "abc",
        "model_count": 1,
        "records": [
            {
                "canonical_model_id": "VINM-001",
                "slices": {
                    "vin_identity": {
                        "status": "verified",
                        "evidence_refs": [],  # empty! should fail
                        "conflict_flag": False,
                    }
                },
            }
        ],
    })
    errors = validate_ledger()
    assert any("evidence_refs is empty" in e for e in errors)


def test_ledger_conflict_without_notes(redirect_paths):
    _write_json(redirect_paths["ledger_schema"], {
        "type": "object",
        "required": ["schema_version", "generated_at", "lfs_sha256", "model_count", "records"],
        "properties": {
            "schema_version": {"type": "string"},
            "generated_at": {"type": "string"},
            "lfs_sha256": {"type": "string"},
            "model_count": {"type": "integer"},
            "records": {"type": "array"},
        },
    })
    _write_json(redirect_paths["ledger_file"], {
        "schema_version": "1.0",
        "generated_at": "2026-12-10",
        "lfs_sha256": "abc",
        "model_count": 1,
        "records": [
            {
                "canonical_model_id": "VINM-001",
                "slices": {
                    "vin_identity": {
                        "status": "evidence_pending_review",
                        "evidence_refs": ["https://example.com"],
                        "conflict_flag": True,
                        "notes": None,  # should fail
                    }
                },
            }
        ],
    })
    errors = validate_ledger()
    assert any("conflict_flag" in e and "notes" in e for e in errors)
