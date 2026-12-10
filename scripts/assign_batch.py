"""
assign_batch.py
===============
Select the next N models with gaps for a given agent and create a task.

Usage:
    python scripts/assign_batch.py \
        --agent gemini \
        --slice fluids_engine_trans \
        --batch-size 20 \
        --ledger orchestration/ledger/gap_ledger.json

Prints the created task_id on stdout.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "orchestration" / "task_queue"))
from queue_manager import create_task  # noqa: E402

LEDGER_PATH = Path("orchestration/ledger/gap_ledger.json")
REGISTRY_PATH = Path("orchestration/agent_registry/agents.json")


def _load_json(path: Path) -> dict | list:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _agent_eligible(agent_id: str) -> bool:
    if not REGISTRY_PATH.exists():
        return True
    data = _load_json(REGISTRY_PATH)
    agents = {a["id"]: a for a in data.get("agents", [])}
    agent = agents.get(agent_id, {})
    if not agent.get("free_tier_verified", False):
        print(
            f"WARNING: agent {agent_id!r} has free_tier_verified=false. "
            "Proceeding — ensure quota is available.",
            file=sys.stderr,
        )
    status = agent.get("status", "unknown")
    if status in ("credit_gated", "pending_verification", "pending_activation_verification"):
        print(
            f"ERROR: agent {agent_id!r} status is {status!r}. "
            "Cannot assign tasks until manually activated.",
            file=sys.stderr,
        )
        return False
    return True


def select_gap_models(ledger: dict, slice_name: str, batch_size: int) -> list[str]:
    """Return up to batch_size canonical_model_ids that have a gap in slice_name."""
    gaps = []
    for rec in ledger.get("records", []):
        sl = rec.get("slices", {}).get(slice_name, {})
        if sl.get("status") == "gap":
            gaps.append(rec["canonical_model_id"])
        if len(gaps) >= batch_size:
            break
    return gaps


def main():
    parser = argparse.ArgumentParser(description="Assign an enrichment batch to an agent")
    parser.add_argument("--agent", required=True, help="Agent ID from agents.json")
    parser.add_argument("--slice", required=True, dest="slice_name",
                        help="Slice name to fill (e.g. fluids_engine_trans)")
    parser.add_argument("--batch-size", type=int, default=20)
    parser.add_argument("--ledger", default=str(LEDGER_PATH))
    parser.add_argument("--max-retries", type=int, default=3)
    args = parser.parse_args()

    if not _agent_eligible(args.agent):
        sys.exit(1)

    ledger_path = Path(args.ledger)
    if not ledger_path.exists():
        print(f"ERROR: ledger not found at {ledger_path}. Run generate_gap_ledger.py first.",
              file=sys.stderr)
        sys.exit(1)

    ledger = _load_json(ledger_path)
    model_ids = select_gap_models(ledger, args.slice_name, args.batch_size)

    if not model_ids:
        print(f"No gaps found for slice {args.slice_name!r}. Nothing to assign.")
        sys.exit(0)

    task = create_task(
        agent_id=args.agent,
        model_ids=model_ids,
        slices=[args.slice_name],
        max_retries=args.max_retries,
    )
    print(task["task_id"])


if __name__ == "__main__":
    main()
