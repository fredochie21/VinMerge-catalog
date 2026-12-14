# Component identity -> DDS PR #70 intake mapping

Review-only. `production_eligible` is always `false`; nothing is promoted automatically.

Command: `python scripts/component_identity_to_dds_intake.py --out <file>`
(reads `enrichment/component-identity/*.records.json`).

## Output
| Key | Meaning |
|---|---|
| `pending_dds_records` | Payloads for the DDS admin evidence form (`ReviewedComponentEvidence::submit`, dailydrivesourcing PR #70). A different admin must approve. |
| `research_cases` | `unresolved_fitment` cases (`enrichment/contracts/research-case.schema.json`) for the confirm-then-quote path. No VIN, no PII, `fitment_claim: none`. |
| `gaps` | Per record, the exact blocking fields. |

## Field mapping
| Identity record | PR #70 |
|---|---|
| `identity.engine_code` (engine) / `identity.family_code` (gearbox) | `component_code` |
| `identity.oem_assembly_numbers[0]` | `assembly_number` (required) |
| `hybrid` none / mild_s_hybrid, full | `non_hybrid` / `hybrid` (detail in `scope.hybrid_architecture`); `unknown` and `series_e_power` blocked |
| `applicability.market/production_range/drivetrain` | `scope.*` (unknown or "unconfirmed" values block) |
| evidence `manufacturer` / `oem_catalogue` with HTTPS | `manufacturer` / `manufacturer_parts_catalogue`; all other sources are dropped |
| `intake_extension.maintenance`, `.replacement`, controller/connectors/mounts/ratio | `kind: maintenance` / `interchange` payloads |
| `confidence` | not sent to PR #70; carried in the research case |

PR #70 supports `engine` and `gearbox` only; differential, transfer case and hybrid assembly records
go to research cases. A `direct_replacement` that crosses hybrid states is refused.

## Promotion path
research case -> OEM assembly number + HTTPS manufacturer/EPC/service-manual source + exact scope ->
add `intake_extension` -> re-run -> admin submits -> second admin approves.

## Current state
All Serena records are research cases (no assembly numbers; Nissan service manual and EPC are gated).
`nissan-nonreserved.coverage.json` lists 30 Nissan models that need research. `NISSAN_X_TRAIL` is excluded
because task `task-chatgpt-20261213T073000Z-c01313` reserves it.
