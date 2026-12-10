# VinMerge Multi-Agent Orchestration Architecture

> Branch: `kiro/multi-agent-orchestration-v1`
> Status: Initial implementation — in review

## Overview

This system coordinates multiple AI agents to enrich all 825 canonical vehicle models
in the VinMerge East Africa catalog without depending on any single provider, without
fabricating evidence, and within verified free-tier allowances only.

## Core components

```
orchestration/
├── agent_registry/agents.json          # Verified per-agent capabilities + status
├── ledger/gap_ledger_schema.json        # Schema for the per-model gap ledger
├── ledger/gap_ledger.json               # Live gap ledger (generated, not hand-edited)
├── task_queue/queue_schema.json         # Task record schema
├── task_queue/queue_manager.py          # Claim / checkpoint / complete / fail logic
├── task_queue/tasks/                    # Active task files (one JSON per task)
├── task_queue/archive/                  # Completed and cancelled tasks
├── conflict_detection/conflict_check.py # Evidence conflict detection
├── validation/deterministic_validator.py# Schema + safety validation (no AI)
├── dashboard.json                       # Machine-readable status (CI-generated)
└── DASHBOARD.md                         # Human-readable coverage summary (CI-generated)

scripts/
├── generate_gap_ledger.py               # One-shot: build ledger from phase1 slices
├── assign_batch.py                      # Create a task for the next N gap models
├── status_dashboard.py                  # Regenerate dashboard.json + DASHBOARD.md

.github/workflows/
├── multi-agent-orchestration-ci.yml     # Runs on every push: validates + tests
├── gap-ledger-report.yml                # Daily: regenerate dashboard artifact
├── gemini-research-pilot.yml            # (existing) Gemini AI research
├── gemini-bridge-probe.yml              # (existing) Gemini connectivity check
├── phase2-enrichment-runner.yml         # (existing) Phase 2 enrichment
└── visual-ingestion-ci.yml              # (existing) Visual schema CI
```

## Task lifecycle

```
queued → claimed → in_progress → awaiting_review → (manual gate) → completed
                               ↘ checkpoint → resumed → ...
                ↘ failed → requeued (up to max_retries) → cancelled
```

Tasks live as JSON files in `orchestration/task_queue/tasks/`.
Completed and cancelled tasks move to `archive/`.

## Gap ledger

A flat JSON array of 825 records, one per canonical model.
Each record has 14 enrichment slices, each with status:

| Status | Meaning |
|---|---|
| `gap` | No evidence yet |
| `in_progress` | A task is active |
| `evidence_pending_review` | Agent submitted evidence; human review needed |
| `verified` | Independently reviewed and accepted |
| `not_applicable` | Slice does not apply to this model |

**Rule:** A slice may not be set to `verified` by any agent.
Only a human reviewer (via PR approval) may set it.

## Agent selection

Agents are selected by:
1. `free_tier_verified = true` first
2. `status = active` or `connected`
3. Not in cooldown (`cooldown_until < now`)
4. Remaining retries available

Agents with `status = credit_gated`, `pending_verification`, or
`pending_activation_verification` receive no automatic task assignments.

## Evidence and conflict rules

- Every evidence ref must be a URL to a public, citable source.
- No agent may assert a vehicle specification without citing a source.
- If two agents submit different evidence refs for the same model+slice,
  `conflict_check.py` flags the slice with `conflict_flag=true`.
- Conflicted slices stay at `evidence_pending_review` until human resolution.

## Security and cost controls

- No paid API requests. Only verified free allowances.
- `MY_GEMINI_KEY` is the only secret in use; it is already set.
- No automatic merges to `main`.
- No production deployments from this branch.
- LFS master (`catalog/VINMERGE_East_Africa_MASTER_CATALOG_825_*.json`) is never modified.
- Private VINs and customer data are never transmitted to any external provider.

## DDS integration

`fredochie21/dailydrivesourcing` returned HTTP 404 from the public API.
This means it is either private or was renamed.
DDS integration work is blocked until the repo is confirmed accessible.
All orchestration infrastructure here is designed to be repo-agnostic;
the gap ledger and task queue are in VinMerge-catalog until DDS is accessible.

## First-run setup

```bash
# 1. Generate the gap ledger from phase1 slices
python scripts/generate_gap_ledger.py

# 2. Assign a batch to Gemini (the only verified-active AI agent)
python scripts/assign_batch.py --agent gemini --slice fluids_engine_trans --batch-size 20

# 3. Check coverage
python scripts/status_dashboard.py
```

## Outstanding gaps

| Item | Blocker |
|---|---|
| DDS repo access | Repo is private or renamed; confirm current name |
| Hercules activation | Programmatic execution not confirmed |
| Claude activation | Programmatic execution not confirmed |
| OpenCode activation | Free-tier limits not confirmed |
| GitHub Copilot activation | Verified activation required |
| Antigravity workstream | Credit authorisation required (Issue #13) |
