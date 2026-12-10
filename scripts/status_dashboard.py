"""
status_dashboard.py
===================
Emit a machine-readable JSON dashboard + a human-readable Markdown summary
covering agent status, task queue state, and gap coverage per slice.

Usage:
    python scripts/status_dashboard.py \
        --ledger orchestration/ledger/gap_ledger.json \
        --out    orchestration/dashboard.json \
        --md     orchestration/DASHBOARD.md
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

REGISTRY_PATH = Path("orchestration/agent_registry/agents.json")
QUEUE_DIR = Path("orchestration/task_queue/tasks")
ARCHIVE_DIR = Path("orchestration/task_queue/archive")

ALL_SLICES = [
    "vin_identity", "model_variant_identity", "oem_parts_context",
    "vin_history_context", "aliases_cross_reference", "regional_relevance",
    "provenance_confidence", "specs_configuration", "maintenance_regional",
    "fluids_engine_trans", "fluids_coolant", "battery_spec",
    "tyres_wheels", "imagery_rights_cleared",
]

SLICE_LABELS = {
    "vin_identity":            "VIN identity",
    "model_variant_identity":  "Variant identity",
    "oem_parts_context":       "OEM parts context",
    "vin_history_context":     "VIN history",
    "aliases_cross_reference": "Aliases / xref",
    "regional_relevance":      "Regional relevance",
    "provenance_confidence":   "Provenance confidence",
    "specs_configuration":     "Specs & config",
    "maintenance_regional":    "Maintenance (regional)",
    "fluids_engine_trans":     "Engine/trans fluids",
    "fluids_coolant":          "Coolant",
    "battery_spec":            "Battery spec",
    "tyres_wheels":            "Tyres & wheels",
    "imagery_rights_cleared":  "Rights-cleared imagery",
}


def _load_json(path: Path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _load_all_tasks(directory: Path) -> list[dict]:
    tasks = []
    if not directory.exists():
        return tasks
    for p in sorted(directory.glob("task-*.json")):
        try:
            tasks.append(_load_json(p))
        except Exception:
            pass
    return tasks


def build_dashboard(ledger_path: Path | None) -> dict:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # --- Agent registry ---
    agent_summary: list[dict] = []
    if REGISTRY_PATH.exists():
        data = _load_json(REGISTRY_PATH)
        for a in data.get("agents", []):
            agent_summary.append({
                "id": a["id"],
                "status": a.get("status"),
                "free_tier_verified": a.get("free_tier_verified"),
                "execution_mode": a.get("execution_mode"),
            })

    # --- Task queue ---
    active_tasks = _load_all_tasks(QUEUE_DIR)
    archived_tasks = _load_all_tasks(ARCHIVE_DIR)
    all_tasks = active_tasks + archived_tasks

    task_by_status: dict[str, int] = {}
    for t in all_tasks:
        s = t.get("status", "unknown")
        task_by_status[s] = task_by_status.get(s, 0) + 1

    # --- Gap coverage ---
    coverage: dict[str, dict] = {
        sl: {"gap": 0, "in_progress": 0, "evidence_pending_review": 0,
             "verified": 0, "not_applicable": 0}
        for sl in ALL_SLICES
    }
    model_count = 0

    if ledger_path and ledger_path.exists():
        ledger = _load_json(ledger_path)
        model_count = ledger.get("model_count", 0)
        for rec in ledger.get("records", []):
            for sl in ALL_SLICES:
                sv = rec.get("slices", {}).get(sl, {})
                status = sv.get("status", "gap")
                if status in coverage[sl]:
                    coverage[sl][status] += 1
                else:
                    coverage[sl]["gap"] += 1

    coverage_summary = []
    for sl in ALL_SLICES:
        c = coverage[sl]
        total = model_count or 1
        verified = c["verified"]
        evidence = c["evidence_pending_review"]
        gap = c["gap"]
        pct_complete = round((verified + evidence) / total * 100, 1)
        coverage_summary.append({
            "slice": sl,
            "label": SLICE_LABELS[sl],
            "gap": gap,
            "in_progress": c["in_progress"],
            "evidence_pending_review": evidence,
            "verified": verified,
            "pct_complete": pct_complete,
        })

    return {
        "generated_at": now,
        "model_count": model_count,
        "agents": agent_summary,
        "task_queue": {
            "active": len(active_tasks),
            "archived": len(archived_tasks),
            "by_status": task_by_status,
        },
        "coverage": coverage_summary,
    }


def render_markdown(dash: dict) -> str:
    lines = [
        "# VinMerge Multi-Agent Orchestration Dashboard",
        f"",
        f"_Generated: {dash['generated_at']} | Models: {dash['model_count']}_",
        "",
        "## Agent Status",
        "",
        "| Agent | Status | Free tier | Execution |",
        "|-------|--------|-----------|-----------|",
    ]
    for a in dash["agents"]:
        ft = "✓" if a.get("free_tier_verified") else "?"
        lines.append(
            f"| {a['id']} | {a['status']} | {ft} | {a['execution_mode']} |"
        )

    lines += [
        "",
        "## Task Queue",
        "",
    ]
    tq = dash["task_queue"]
    lines.append(f"Active: **{tq['active']}** | Archived: **{tq['archived']}**")
    lines.append("")
    if tq["by_status"]:
        lines.append("| Status | Count |")
        lines.append("|--------|-------|")
        for s, n in sorted(tq["by_status"].items()):
            lines.append(f"| {s} | {n} |")

    lines += [
        "",
        "## Enrichment Coverage",
        "",
        "| Slice | Gap | In Progress | Evidence⟳Review | Verified | % Done |",
        "|-------|-----|-------------|-----------------|----------|--------|",
    ]
    for c in dash["coverage"]:
        lines.append(
            f"| {c['label']} | {c['gap']} | {c['in_progress']} "
            f"| {c['evidence_pending_review']} | {c['verified']} | {c['pct_complete']}% |"
        )

    lines.append("")
    lines.append(
        "_This file is auto-generated. Do not edit manually. "
        "Re-run `scripts/status_dashboard.py` to refresh._"
    )
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Generate orchestration status dashboard")
    parser.add_argument("--ledger", default="orchestration/ledger/gap_ledger.json")
    parser.add_argument("--out", default="orchestration/dashboard.json")
    parser.add_argument("--md", default="orchestration/DASHBOARD.md")
    args = parser.parse_args()

    ledger_path = Path(args.ledger)
    dash = build_dashboard(ledger_path if ledger_path.exists() else None)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(dash, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    print(f"Dashboard JSON written to {out_path}")

    md_path = Path(args.md)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write(render_markdown(dash))
    print(f"Dashboard Markdown written to {md_path}")


if __name__ == "__main__":
    main()
