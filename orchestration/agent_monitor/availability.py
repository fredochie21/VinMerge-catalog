"""
availability.py
===============
Agent availability monitor: checks whether each registered agent can actually
accept tasks right now, based on its execution_mode and current status.

No external API calls are made. Availability is determined from:
  1. The agent's status in agents.json
  2. The presence of required secrets (checked via environment variable names)
  3. The cooldown state of recent failed tasks

This runs as part of CI and as a pre-flight check before assign_batch.py.

Usage:
    python orchestration/agent_monitor/availability.py [--json]
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REGISTRY_FILE = Path(__file__).parent.parent / "agent_registry" / "agents.json"
QUEUE_DIR = Path(__file__).parent.parent / "task_queue" / "tasks"

# Statuses that mean the agent cannot receive new tasks
UNAVAILABLE_STATUSES = {
    "pending_verification",
    "pending_activation_verification",
    "credit_gated",
    "inactive",
    "suspended",
}

# Statuses where the agent is available but with caveats
CONDITIONAL_STATUSES = {
    "connected",   # quota unknown — allow but warn
}


def _load_json(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _env_secret_present(ref: str) -> bool:
    """Return True if the named environment variable is set and non-empty."""
    return bool(os.environ.get(ref, "").strip())


def _has_active_cooldown(agent_id: str) -> tuple[bool, str | None]:
    """Return (in_cooldown, cooldown_until_iso) for the most recent failed task."""
    if not QUEUE_DIR.exists():
        return False, None
    now = datetime.now(timezone.utc)
    latest_cooldown = None
    for p in QUEUE_DIR.glob(f"task-{agent_id}-*.json"):
        try:
            task = _load_json(p)
        except Exception:
            continue
        cu = task.get("cooldown_until")
        if cu:
            cu_dt = datetime.strptime(cu, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            if cu_dt > now:
                if latest_cooldown is None or cu_dt > datetime.strptime(
                    latest_cooldown, "%Y-%m-%dT%H:%M:%SZ"
                ).replace(tzinfo=timezone.utc):
                    latest_cooldown = cu
    if latest_cooldown:
        return True, latest_cooldown
    return False, None


def check_agent(agent: dict) -> dict:
    """
    Returns an availability record for one agent.
    Fields: id, available (bool), reason, warnings (list).
    """
    aid = agent["id"]
    status = agent.get("status", "unknown")
    mode = agent.get("execution_mode", "unknown")
    warnings: list[str] = []

    # Hard unavailability
    if status in UNAVAILABLE_STATUSES:
        return {
            "id": aid,
            "available": False,
            "reason": f"status={status!r} — not eligible for task assignment",
            "warnings": [],
        }

    if status == "unknown":
        return {
            "id": aid,
            "available": False,
            "reason": "status is unknown — cannot determine availability",
            "warnings": [],
        }

    # Check required secret for modes that need one
    secret_ref = agent.get("secret_ref") or agent.get("webhook_ref")
    if secret_ref:
        if not _env_secret_present(secret_ref):
            # In CI the secret will be present if configured; locally it may not be.
            # We warn rather than hard-fail — the actual call will fail if missing.
            warnings.append(
                f"Secret {secret_ref!r} not found in environment. "
                "Tasks will fail if assigned in an environment without this secret."
            )

    # Cooldown check
    in_cooldown, cooldown_until = _has_active_cooldown(aid)
    if in_cooldown:
        return {
            "id": aid,
            "available": False,
            "reason": f"Agent is in cooldown until {cooldown_until}",
            "warnings": warnings,
        }

    # Conditional availability — quota unknown
    if status in CONDITIONAL_STATUSES:
        warnings.append(
            f"status={status!r}: free-tier quota not confirmed. "
            "Monitor usage carefully."
        )

    # Manual handoff is never autonomously available
    if mode == "manual_handoff":
        return {
            "id": aid,
            "available": False,
            "reason": "execution_mode=manual_handoff — requires human assignment",
            "warnings": warnings,
        }

    return {
        "id": aid,
        "available": True,
        "reason": f"status={status!r}, mode={mode!r}",
        "warnings": warnings,
    }


def check_all() -> list[dict]:
    if not REGISTRY_FILE.exists():
        print(f"ERROR: agents.json not found at {REGISTRY_FILE}", file=sys.stderr)
        sys.exit(1)
    data = _load_json(REGISTRY_FILE)
    return [check_agent(a) for a in data.get("agents", [])]


def main():
    emit_json = "--json" in sys.argv
    results = check_all()

    if emit_json:
        print(json.dumps({"checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                          "agents": results}, indent=2))
        return

    available = [r for r in results if r["available"]]
    unavailable = [r for r in results if not r["available"]]

    print(f"\nAgent availability — {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    print(f"{'='*60}")
    print(f"Available ({len(available)}):")
    for r in available:
        warn = f" ⚠ {'; '.join(r['warnings'])}" if r["warnings"] else ""
        print(f"  ✓ {r['id']:25s}  {r['reason']}{warn}")

    print(f"\nUnavailable ({len(unavailable)}):")
    for r in unavailable:
        print(f"  ✗ {r['id']:25s}  {r['reason']}")

    print()


if __name__ == "__main__":
    main()
