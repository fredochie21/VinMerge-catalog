"""Tests for conflict detection. No network, no external dependencies."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "orchestration" / "conflict_detection"))
from conflict_check import apply_submission, _hash_refs  # noqa: E402

SAMPLE_LEDGER = {
    "schema_version": "1.0",
    "generated_at": "2026-12-10",
    "lfs_sha256": "21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969",
    "model_count": 2,
    "records": [
        {
            "canonical_model_id": "VINM-001",
            "make": "Honda",
            "model": "Fit",
            "year_range": "2008-2020",
            "slices": {
                "fluids_engine_trans": {
                    "status": "gap",
                    "agent_id": None,
                    "task_id": None,
                    "evidence_refs": [],
                    "last_updated": None,
                    "conflict_flag": False,
                    "notes": None,
                }
            },
        },
        {
            "canonical_model_id": "VINM-002",
            "make": "Nissan",
            "model": "X-Trail",
            "year_range": "2007-2022",
            "slices": {
                "fluids_engine_trans": {
                    "status": "evidence_pending_review",
                    "agent_id": "gemini",
                    "task_id": "task-gemini-20261209T100000Z",
                    "evidence_refs": ["https://example.com/nissan-xtail-fluids"],
                    "last_updated": "2026-12-09",
                    "conflict_flag": False,
                    "notes": None,
                }
            },
        },
    ],
}

import copy


def _fresh_ledger():
    return copy.deepcopy(SAMPLE_LEDGER)


def test_apply_new_evidence():
    ledger = _fresh_ledger()
    submission = {
        "agent_id": "gemini",
        "task_id": "task-gemini-20261210T073000Z",
        "records": [
            {
                "canonical_model_id": "VINM-001",
                "slice": "fluids_engine_trans",
                "evidence_refs": ["https://honda.com/fit-manual"],
                "notes": "Official Honda manual",
            }
        ],
    }
    ledger, conflicts, applied = apply_submission(ledger, submission)
    assert len(conflicts) == 0
    assert "VINM-001/fluids_engine_trans" in applied
    sl = ledger["records"][0]["slices"]["fluids_engine_trans"]
    assert sl["status"] == "evidence_pending_review"
    assert sl["conflict_flag"] is False
    assert "https://honda.com/fit-manual" in sl["evidence_refs"]


def test_no_conflict_same_evidence():
    """Same refs from same agent = no conflict (idempotent re-submission)."""
    ledger = _fresh_ledger()
    submission = {
        "agent_id": "gemini",
        "task_id": "task-gemini-20261210T073000Z",
        "records": [
            {
                "canonical_model_id": "VINM-002",
                "slice": "fluids_engine_trans",
                "evidence_refs": ["https://example.com/nissan-xtail-fluids"],
            }
        ],
    }
    ledger, conflicts, applied = apply_submission(ledger, submission)
    assert len(conflicts) == 0
    assert "VINM-002/fluids_engine_trans" in applied


def test_conflict_different_evidence():
    """Different refs for a slice that already has evidence → conflict flagged."""
    ledger = _fresh_ledger()
    submission = {
        "agent_id": "opencode",
        "task_id": "task-opencode-20261210T080000Z",
        "records": [
            {
                "canonical_model_id": "VINM-002",
                "slice": "fluids_engine_trans",
                "evidence_refs": ["https://nissan-owner.com/different-source"],
            }
        ],
    }
    ledger, conflicts, applied = apply_submission(ledger, submission)
    assert len(conflicts) == 1
    assert "VINM-002/fluids_engine_trans" in conflicts[0]
    # Slice must remain with conflict flag
    sl = ledger["records"][1]["slices"]["fluids_engine_trans"]
    assert sl["conflict_flag"] is True
    assert "CONFLICT" in (sl["notes"] or "")
    # Not applied
    assert "VINM-002/fluids_engine_trans" not in applied


def test_unknown_model_id():
    ledger = _fresh_ledger()
    submission = {
        "agent_id": "gemini",
        "task_id": "task-gemini-20261210T073000Z",
        "records": [
            {
                "canonical_model_id": "VINM-999",
                "slice": "fluids_engine_trans",
                "evidence_refs": ["https://example.com/fake"],
            }
        ],
    }
    ledger, conflicts, applied = apply_submission(ledger, submission)
    assert len(conflicts) == 1
    assert "VINM-999" in conflicts[0]
    assert len(applied) == 0


def test_hash_refs_order_independent():
    a = _hash_refs(["https://b.com", "https://a.com"])
    b = _hash_refs(["https://a.com", "https://b.com"])
    assert a == b


def test_hash_refs_preserves_case_sensitive_path():
    a = _hash_refs(["https://example.com/Page"])
    b = _hash_refs(["https://example.com/page"])
    assert a != b


def test_missing_fields_in_submission():
    ledger = _fresh_ledger()
    submission = {
        "agent_id": "gemini",
        "records": [{"canonical_model_id": "VINM-001"}],  # missing slice
    }
    ledger, conflicts, applied = apply_submission(ledger, submission)
    assert len(conflicts) >= 1
