# Repository-wide manufacturer batch reconciliation

**Date:** 2026-12-11  
**Branch:** `research/audit-continuation-2026-12-11`  
**Authoritative scope:** `orchestration/ledger/gap_ledger.json` on `main` (825 canonical IDs).

## Result

**PASS — manual repository-data reconciliation across all 50 existing manufacturer batches.**

This is not a claim that `scripts/validate_manufacturer_batch_coverage.py` was executed. The script was inspected, and its principal read-only checks were independently reproduced against the 50 fetched batch files and the authoritative 825-model gap ledger. A checked-out repository runtime is still required to execute the script itself.

## Checks completed

For every one of the 50 batch files:
- The batch has one manufacturer and its canonical ID set exactly matches all IDs for that manufacturer in the 825-model gap ledger.
- IDs are unique within the batch.
- Profiles refer only to canonical IDs assigned to that batch.
- `not_yet_researched` exactly matches canonical rows marked `NOT_YET_RESEARCHED`.
- Profile-record, profiled-model and pending-model counts match the corresponding manufacturer entry in the checkpoint index.

The exact-scope comparison found two defects, both corrected:
1. **Infiniti:** the batch contained noncanonical `INFINITI_Q30` and `INFINITI_Q70` instead of canonical `INFINITI_G` and `INFINITI_M`. The batch now matches the gap ledger. The missing canonical IDs are queued, not assigned speculative profiles.
2. **Scania:** the batch contained noncanonical `SCANIA_XT` instead of canonical `SCANIA_K_SERIES`. K Series is now queued. XT evidence is retained as an unassigned observation and is not transferred to K Series.

## Current aggregate

| Measure | Count |
|---|---:|
| Canonical models in 825-model ledger | 825 |
| Manufacturer batches | 50 |
| Canonical models covered by batches | 617 |
| Canonical models with one or more profiles | 278 |
| Profile evidence records | 300 |
| Batched canonical models still unprofiled | 339 |
| Canonical models outside batches | 208 |
| Gemini-reserved IDs | 20 |
| Unreserved IDs outside batches | 188 |

The index arithmetic reconciles: 278 + 339 = 617. Profile records are evidence records, not a count of unique models and not a completeness score.

## Gemini reservation reconciliation

Task `task-gemini-20261210T063739Z-ffe45f` was read directly from the task queue. It remains `queued`, with 20 reserved model IDs. Claim/completion timestamps, evidence branch, evidence commit and output artifact are all null. No completed Gemini output was found in the task record. The 20 reserved IDs remain reserved and were not reassigned.

## Not yet executed

- The actual Python invocation of `scripts/validate_manufacturer_batch_coverage.py` in a repository checkout.
- `scripts/validate_audit_checkpoint.py`, which still requires the corrected 825-model identifier snapshot and exact populated audit case register.
- A full field-level verification promotion into the authoritative gap ledger.

## Safeguards

No main-branch writes, merge, rebase, force-push, production catalogue rewrite, fitment creation, paid data purchase or unsupported compatibility inference occurred. The LN147 source conflict remains unresolved and must not be promoted.
