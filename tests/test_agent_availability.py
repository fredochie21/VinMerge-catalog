"""Tests for agent availability monitor. No network, no external dependencies."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "orchestration" / "agent_monitor"))
import availability as av


SAMPLE_AGENTS = [
    {"id": "gemini", "status": "active", "execution_mode": "github_actions",
     "secret_ref": "MY_GEMINI_KEY", "free_tier_verified": True},
    {"id": "claude", "status": "pending_verification", "execution_mode": "manual_handoff",
     "free_tier_verified": False},
    {"id": "chatgpt", "status": "connected", "execution_mode": "github_app",
     "free_tier_verified": False},
    {"id": "antigravity", "status": "credit_gated", "execution_mode": "github_actions",
     "free_tier_verified": False},
    {"id": "kiro_crew", "status": "active", "execution_mode": "in_session",
     "free_tier_verified": True},
    {"id": "triggercmd", "status": "pending_verification", "execution_mode": "webhook",
     "webhook_ref": "TRIGGERCMD_TOKEN", "free_tier_verified": True},
    {"id": "manual_agent", "status": "active", "execution_mode": "manual_handoff",
     "free_tier_verified": False},
]


@pytest.fixture(autouse=True)
def redirect_registry(tmp_path, monkeypatch):
    registry = tmp_path / "agents.json"
    registry.write_text(json.dumps({"schema_version": "1.1", "agents": SAMPLE_AGENTS}),
                        encoding="utf-8")
    queue_dir = tmp_path / "tasks"
    queue_dir.mkdir()
    monkeypatch.setattr(av, "REGISTRY_FILE", registry)
    monkeypatch.setattr(av, "QUEUE_DIR", queue_dir)


def test_active_github_actions_available():
    r = av.check_agent(SAMPLE_AGENTS[0])  # gemini
    assert r["available"] is True


def test_pending_verification_unavailable():
    r = av.check_agent(SAMPLE_AGENTS[1])  # claude
    assert r["available"] is False
    assert "pending_verification" in r["reason"]


def test_credit_gated_unavailable():
    r = av.check_agent(SAMPLE_AGENTS[3])  # antigravity
    assert r["available"] is False
    assert "credit_gated" in r["reason"]


def test_manual_handoff_unavailable_even_when_active():
    r = av.check_agent(SAMPLE_AGENTS[6])  # manual_agent — active but manual
    assert r["available"] is False
    assert "manual_handoff" in r["reason"]


def test_connected_available_with_warning():
    r = av.check_agent(SAMPLE_AGENTS[2])  # chatgpt — connected
    assert r["available"] is True
    assert any("quota" in w for w in r["warnings"])


def test_triggercmd_pending_unavailable():
    r = av.check_agent(SAMPLE_AGENTS[5])  # triggercmd — pending_verification
    assert r["available"] is False


def test_in_session_active_available():
    r = av.check_agent(SAMPLE_AGENTS[4])  # kiro_crew
    assert r["available"] is True


def test_check_all_returns_all_agents():
    results = av.check_all()
    ids = [r["id"] for r in results]
    assert set(ids) == {a["id"] for a in SAMPLE_AGENTS}


def test_check_all_available_count():
    results = av.check_all()
    available = [r for r in results if r["available"]]
    # gemini (active/ga), chatgpt (connected/ga), kiro_crew (active/in_session)
    assert len(available) == 3


def test_cooldown_makes_unavailable(tmp_path, monkeypatch):
    queue_dir = tmp_path / "tasks"
    queue_dir.mkdir(exist_ok=True)
    monkeypatch.setattr(av, "QUEUE_DIR", queue_dir)

    # Write a task with a future cooldown for gemini
    task = {
        "task_id": "task-gemini-20261210T073000Z-abc123",
        "status": "queued",
        "agent_id": "gemini",
        "cooldown_until": "2099-01-01T00:00:00Z",
    }
    (queue_dir / "task-gemini-20261210T073000Z-abc123.json").write_text(
        json.dumps(task), encoding="utf-8"
    )

    r = av.check_agent(SAMPLE_AGENTS[0])  # gemini
    assert r["available"] is False
    assert "cooldown" in r["reason"].lower()
