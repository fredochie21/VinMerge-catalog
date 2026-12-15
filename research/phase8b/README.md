# Phase 8B — priority vehicle intelligence enrichment

Research-only package for five DDS staging acceptance identifiers.

## Files

- `priority_vehicle_profiles.json` — VinMerge-compatible model-level enrichment records with explicit confidence/evidence levels and null unresolved values.
- `evidence_register.json` — source URLs and source-scope descriptions.
- `unresolved_conflicts.md` — variant conflicts and outstanding OEM confirmation requirements.
- `regression_inputs.json` — deterministic input vectors and negative assertions.

## Branch isolation

Branch: `research/phase-8b-priority-vehicle-intelligence-20261215`

Base: `main` at `304d4564b61dab869cc85c8758b1e0cbb5ed6737`.

No DDS repository, UI, staging database, integration branch, master LFS catalogue, CI workflow, shared gap ledger, inventory, pricing, or production data was modified.

## Acceptance status

- Five priority identifiers represented.
- Exact factory build confirmation: 0/5.
- Model/type-level specifications: populated only where source-backed.
- Service fluids and intervals: intentionally unresolved.
- Fresh cross-manufacturer parser fixtures: Subaru, Honda and Toyota public catalogue examples; Toyota examples are parser-only and not vehicle-decoded.
- No paid APIs used.
- Records remain research-only and not production eligible.

## Important

Do not import the candidate engine/gearbox values as exact-VIN fitment. Use OEM VIN/frame EPC or factory data-card lookups to resolve the outstanding conflicts before any verified transition.
