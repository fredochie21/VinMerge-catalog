"""
dds_bridge.py
=============
Integration bridge between VinMerge orchestration and Daily Drive Sourcing (DDS).

DDS is a private Laravel/PHP application at fredochie21/dailydrivesourcing.
It owns the customer-facing vehicle identification and parts navigation runtime.

This module provides:
  - Task handoff: convert a completed enrichment task into a DDS import manifest
  - TRIGGERcmd webhook: invoke DDS Artisan commands remotely via HTTPS webhook
  - Coverage audit: read DDS VinMerge coverage gaps via the audit command output format

SECURITY:
  - TRIGGERCMD_TOKEN is never logged or echoed.
  - No customer VINs, PII or inventory data are transmitted to external providers.
  - No DDS database writes happen from this script. It only triggers read-safe commands.
  - Dry-run mode is the default; use --execute to send real webhook calls.

TRIGGERcmd setup:
  1. Install the TRIGGERcmd desktop agent on the machine running DDS.
  2. Create a command entry named "vinmerge-import" that runs:
       php artisan vinmerge:import-enrichment --source=<file> --dry-run
  3. Set the TRIGGERCMD_TOKEN secret in GitHub Actions and locally.
  4. Update TRIGGERCMD_COMMAND_ID below to the ID from your TRIGGERcmd dashboard.

Usage:
    python orchestration/dds_integration/dds_bridge.py --help
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

TRIGGERCMD_API = "https://www.triggercmd.com/api/run"
TRIGGERCMD_COMMAND_ID_ENV = "TRIGGERCMD_COMMAND_ID"
TRIGGERCMD_TOKEN_ENV = "TRIGGERCMD_TOKEN"


# ---------------------------------------------------------------------------
# Manifest builder
# ---------------------------------------------------------------------------

def build_import_manifest(task_file: Path, ledger_file: Path) -> dict:
    """
    Convert a completed enrichment task + gap ledger into a DDS import manifest.
    The manifest lists only evidence-backed, non-conflicted slices ready for import.
    """
    with open(task_file, encoding="utf-8") as fh:
        task = json.load(fh)
    with open(ledger_file, encoding="utf-8") as fh:
        ledger = json.load(fh)

    if task.get("status") not in ("completed", "awaiting_review"):
        raise ValueError(
            f"Task {task['task_id']!r} has status {task['status']!r}. "
            "Only completed or awaiting_review tasks can be imported."
        )

    model_index = {r["canonical_model_id"]: r for r in ledger.get("records", [])}

    importable: list[dict] = []
    skipped: list[dict] = []

    for mid in task.get("model_ids", []):
        rec = model_index.get(mid)
        if not rec:
            skipped.append({"canonical_model_id": mid, "reason": "not_in_ledger"})
            continue

        for sl_name in task.get("slices", []):
            sl = rec.get("slices", {}).get(sl_name, {})
            status = sl.get("status", "gap")
            conflict = sl.get("conflict_flag", False)
            refs = sl.get("evidence_refs") or []

            if conflict:
                skipped.append({
                    "canonical_model_id": mid, "slice": sl_name,
                    "reason": "conflict_unresolved",
                })
                continue
            if status not in ("evidence_pending_review", "verified"):
                skipped.append({
                    "canonical_model_id": mid, "slice": sl_name,
                    "reason": f"status={status}",
                })
                continue
            if not refs:
                skipped.append({
                    "canonical_model_id": mid, "slice": sl_name,
                    "reason": "no_evidence_refs",
                })
                continue

            importable.append({
                "canonical_model_id": mid,
                "make": rec.get("make"),
                "model": rec.get("model"),
                "slice": sl_name,
                "evidence_refs": refs,
                "agent_id": sl.get("agent_id"),
                "review_required": status == "evidence_pending_review",
            })

    manifest = {
        "schema_version": "1.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_task_id": task["task_id"],
        "source_branch": task.get("evidence_branch"),
        "importable_count": len(importable),
        "skipped_count": len(skipped),
        "production_eligible": False,  # always false until human review
        "records": importable,
        "skipped": skipped,
    }
    return manifest


# ---------------------------------------------------------------------------
# TRIGGERcmd webhook
# ---------------------------------------------------------------------------

def trigger_dds_command(
    command_id: str,
    token: str,
    params: dict | None = None,
    dry_run: bool = True,
) -> dict:
    """
    Fire a TRIGGERcmd webhook to invoke a DDS Artisan command on the local machine.
    Returns the API response dict.
    Raises RuntimeError on HTTP errors.
    """
    if dry_run:
        print(f"[dds_bridge] DRY RUN: would POST to TRIGGERcmd command_id={command_id!r}")
        return {"dry_run": True, "command_id": command_id, "params": params}

    payload = {"trigger": command_id}
    if params:
        payload["params"] = json.dumps(params)

    req = urllib.request.Request(
        TRIGGERCMD_API,
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"TRIGGERcmd HTTP {exc.code}: {exc.read().decode()[:200]}") from None
    except Exception as exc:
        raise RuntimeError(f"TRIGGERcmd request failed: {exc}") from None


def trigger_vinmerge_import(manifest_path: Path, dry_run: bool = True) -> dict:
    """
    Invoke the DDS 'vinmerge-import' TRIGGERcmd command with the manifest path.
    The DDS machine must have TRIGGERcmd installed and the command configured.
    """
    token = os.environ.get(TRIGGERCMD_TOKEN_ENV, "").strip()
    command_id = os.environ.get(TRIGGERCMD_COMMAND_ID_ENV, "").strip()

    if not token:
        raise RuntimeError(
            f"TRIGGERcmd token not set. Export {TRIGGERCMD_TOKEN_ENV} or "
            "set it as a GitHub Actions secret."
        )
    if not command_id:
        raise RuntimeError(
            f"TRIGGERcmd command ID not set. Export {TRIGGERCMD_COMMAND_ID_ENV}."
        )

    return trigger_dds_command(
        command_id=command_id,
        token=token,
        params={"manifest": str(manifest_path)},
        dry_run=dry_run,
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="DDS integration bridge")
    sub = parser.add_subparsers(dest="command")

    p_manifest = sub.add_parser("build-manifest", help="Build import manifest from completed task")
    p_manifest.add_argument("--task", required=True, help="Path to completed task JSON")
    p_manifest.add_argument("--ledger", default="orchestration/ledger/gap_ledger.json")
    p_manifest.add_argument("--out", required=True, help="Output manifest path")

    p_trigger = sub.add_parser("trigger", help="Trigger DDS import via TRIGGERcmd")
    p_trigger.add_argument("--manifest", required=True)
    p_trigger.add_argument("--execute", action="store_true",
                           help="Actually send the webhook (default: dry-run)")

    args = parser.parse_args()

    if args.command == "build-manifest":
        manifest = build_import_manifest(Path(args.task), Path(args.ledger))
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(manifest, fh, indent=2)
            fh.write("\n")
        print(f"Manifest written to {out}")
        print(f"  Importable: {manifest['importable_count']}")
        print(f"  Skipped:    {manifest['skipped_count']}")
        print(f"  production_eligible: {manifest['production_eligible']} (always false until human review)")

    elif args.command == "trigger":
        result = trigger_vinmerge_import(Path(args.manifest), dry_run=not args.execute)
        print(json.dumps(result, indent=2))

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
