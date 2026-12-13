# Research batches 003–006 incremental validation

**Date:** 2026-12-11  
**Branch:** `research/audit-continuation-2026-12-11`  
**Scope:** Toyota 003, Nissan 004, Subaru 005, Honda 006 and the manufacturer checkpoint index.

## Result

**PASS — scoped structural reconciliation.** This validates the four batches changed in this checkpoint, not all 50 manufacturer batches or the full 825-model catalogue.

Checks performed:
- Canonical model IDs are unique within each batch.
- Every profile references a canonical model ID in its own batch.
- The `not_yet_researched` list exactly matches rows marked `NOT_YET_RESEARCHED`.
- Profile-record, profiled-model and unprofiled-model counts match the manufacturer checkpoint index.
- Batch arithmetic reconciles: 269 profiled canonical models + 348 unprofiled canonical models = 617 models in existing batches.
- Gemini's existing reservation remains unchanged: task `task-gemini-20261210T063739Z-ffe45f`, 20 reserved IDs.

## Checkpoint counts

| Scope | Profile records | Canonical models with profiles | Unprofiled in batch |
|---|---:|---:|---:|
| Toyota 003 | 25 | 15 | 23 |
| Nissan 004 | 20 | 15 | 14 |
| Subaru 005 | 12 | 12 | 1 |
| Honda 006 | 9 | 7 | 15 |
| All 50 batches | 287 | 269 | 348 |

Outside the existing batches: 208 models, including 20 reserved to Gemini and 188 unreserved.

## Explicit limitations

- This check does not run `scripts/validate_manufacturer_batch_coverage.py` across all 50 batch files.
- It does not run `scripts/validate_audit_checkpoint.py`; the revised exact case register and corrected 825-model identifier snapshot remain unavailable in the committed checkpoint.
- The authoritative 825-model gap ledger and canonical LFS master were not changed.
- New profiles remain evidence-only, pending review and not production eligible.
- No parts fitment or production approval is inferred.
