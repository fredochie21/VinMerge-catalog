# VINMERGE audit continuation checkpoint — 11 December 2026

## Accepted baseline and safeguards

- The revised identifier-audit checkpoint is the active baseline. Superseded findings are withdrawn and must not be reintroduced.
- Canonical source of scope: `orchestration/ledger/gap_ledger.json` on `main`, 825 canonical model IDs, 14 research slices.
- Research branch: `research/audit-continuation-2026-12-11`.
- No production catalogue JSON was rewritten. No part fitment was created. No destructive normalization, namespace flattening, or paid-resource action was performed.
- Every new manufacturer configuration file is evidence-only and marked pending review / not production eligible.

## Cumulative 825-model progress ledger

`orchestration/ledger/progress_ledger_825_2026-12-11.json` contains one status row for every canonical model and can be rebuilt with `scripts/build_progress_ledger.py`.

| Status | Models | Meaning |
|---|---:|---|
| Researched | 661 | At least one slice has evidence pending review or work in progress; not verified |
| Partially verified | 0 | No model currently has a reviewed verified slice in the authoritative gap ledger |
| Fully verified | 0 | No model has all required slices verified |
| Integration-ready | 0 | Requires full verification plus independent integration/release review |
| Unresearched | 164 | All 14 slices remain gaps |

The manufacturer evidence batches below do not silently change these authoritative statuses. They become verified only after source review and integration into the gap ledger.

## Manufacturer evidence batches

50 manufacturer batches are present under `enrichment/research/`, batches 003–052.

- 617 canonical model IDs are covered by the batches, exactly matching all canonical models belonging to those 50 manufacturers.
- 280 canonical models have one or more configuration evidence profiles.
- 302 profile records have been collected.
- 337 canonical models within those 50 manufacturers remain explicitly unprofiled and queued.
- 35 manufacturers / 208 canonical models remain outside these batches.
- 20 model IDs are reserved by the existing Gemini task; 188 of the remaining models are not reserved by that task.

The exact per-manufacturer model IDs, counts, profile counts, outstanding models and agent reservations are recorded in `orchestration/ledger/manufacturer_research_checkpoint_index_2026-12-11.json`.

### Toyota Batch 003

All 38 Toyota canonical models are represented in the batch scope. The requested five families have evidence profiles: Hilux, Land Cruiser, Land Cruiser Prado, Hiace and RAV4. Ten additional Toyota models now have representative Japan-market evidence profiles: Alphard, Vellfire, Noah, Voxy, Sienta, Probox, Harrier, Corolla, Corolla Axio and Corolla Fielder. Toyota now has 17 profiled canonical models / 27 profile records; 21 models remain explicitly queued. Alphard/Vellfire and Noah/Voxy remain separate canonical identities.

The corrected LN147 profile is retained as:
- 5L diesel, 2,985 cc
- 2WD Double Cab
- Manual transmission
- August 1997–July 2004

The Toyota heritage table's contradictory/misaligned representative engine cell is recorded as a source conflict; the chassis-specific EPC catalogue and Eiken application catalogue support the corrected 5L assignment. Do not restore the superseded 1RZ-E / 1,998 cc mapping.

### Nissan Batch 004 continuation

Eight additional evidence records have been added for six canonical models: AD (Y11 and Y12), Caravan (E25 and E26), Kicks e-POWER, March/Micra K12, Navara D23 and Vanette S20. Nissan now has 16 profiled canonical models / 21 profile records; 13 models remain explicitly queued. The records retain market-specific scope, separate e-POWER's series-hybrid generator/traction architecture, and identify the Mazda OEM provenance of the S20 Vanette. No fitment is created.

### Subaru Batch 005 continuation

Five additional evidence profiles have been added for Exiga, Justy, Legacy, Outback and Tribeca. Subaru now has 13 profiled canonical models / 13 profile records; all 13 canonical Subaru batch models have at least one evidence profile. Profiles remain market/model-year scoped and pending review. No parts fitment is created.

### Honda Batch 006 continuation

Four additional evidence profiles have been added across Accord CU2, Odyssey RB3/RB4 and RC1/RC2/RC4, and Freed GB3/GB4/GP3. Honda now has eight profiled canonical models / ten profile records; 14 models remain explicitly queued. Profiles are Japan-market representative configurations, pending review and not production eligible.

### Subsequent evidence batches

- 004 Nissan
- 005 Subaru
- 006 Honda
- 007 Mazda
- 008 Mitsubishi
- 009 Suzuki
- 010 Isuzu
- 011 Daihatsu
- 012 Hyundai
- 013 Kia
- 014 Lexus
- 015 BMW
- 016 Mercedes-Benz
- 017 Volkswagen
- 018 Ford
- 019 Land Rover
- 020 Peugeot
- 021 Renault
- 022 Tata
- 023 Mahindra
- 024 Volvo Cars
- 025 Chevrolet
- 026 Fiat
- 027 Hino
- 028 Mitsubishi Fuso
- 029 UD Trucks
- 030 MG
- 031 BYD
- 032 Chery
- 033 Geely
- 034 JAC
- 035 GWM
- 036 HAVAL
- 037 Changan
- 038 Jaguar
- 039 Citroën
- 040 Opel
- 041 Maruti Suzuki
- 042 SsangYong
- 043 MINI
- 044 Infiniti
- 045 Cadillac
- 046 Porsche
- 047 Jeep
- 048 Tesla
- 049 Scania
- 050 Volvo Trucks
- 051 MAN
- 052 DAF

These are incremental evidence checkpoints, not manufacturer-completion claims. Market, production period, engine, drivetrain, transmission, body and destination are kept separate wherever the source supports those distinctions. Unsupported fields remain null or queued.

## Latest continuation and batch-scope reconciliation — 11 December 2026

- Mazda Batch 007 now includes two new Japan-market evidence profiles: CX-30 (DM series) and Carol (HB37S/HB97S). The current Mazda batch has nine profiled canonical models and eight queued.
- The 50 batch files were checked in six groups against the authoritative 825-model gap ledger. All 50 manufacturer scopes are now exact and each batch has unique IDs. Two scope defects were corrected:
  - Infiniti: removed noncanonical Q30/Q70 assignments and restored canonical G/M records.
  - Scania: replaced noncanonical XT in the canonical batch with SCANIA_K_SERIES. The XT evidence is preserved separately as an unassigned observation; it is not treated as K Series evidence.
- For all 50 batches, per-file canonical IDs, profile containment, research-pending lists and index counts were checked. The aggregate index now reconciles to 617 batched models, 280 profiled canonical models, 302 evidence records and 337 unprofiled models; 208 remain outside batches.
- Gemini reservation reconciliation: task `task-gemini-20261210T063739Z-ffe45f` remains `queued`; all 20 IDs remain reserved. `claimed_at`, `completed_at`, `evidence_branch`, `evidence_commit` and `output_artifact` are null. No completed agent output exists to count. Do not release or reassign those 20 IDs.
- The exact script `scripts/validate_manufacturer_batch_coverage.py` has been inspected and its checks were reproduced through the GitHub repository data, but the script itself has **not** been executed in a checked-out repository runtime. The 50-file manual reconciliation is not represented as a successful script run. The identifier audit validator remains separately gated on its exact corrected snapshot and case register.
- No 825-model baseline, production catalogue, main branch, or fitment data was modified.

## Audit validation harness

Files added:

- `docs/TOYOTA_BATCH003_INDEPENDENT_VALIDATION_2026-12-11.md` — independent review of the five original Toyota families and ten additional representative profiles; explicit LN147 source conflict.
- `scripts/validate_audit_checkpoint.py`
- `enrichment/research/audit-case-register-2026-12-11.template.json`
- `scripts/validate_manufacturer_batch_coverage.py`

The audit validator is designed to check:
- 83 exact WMI exception rows, including the accepted three-character WMI values ZFA and ZLA;
- 78 exhaustive duplicate groups scoped to `chassis_frame_codes`;
- every confirmed namespace misclassification, with exact current and expected field paths;
- 246 exhaustive descriptive transmission assignments, driven by the exact descriptive-value set in the accepted checkpoint;
- presence of all case values in the corrected 825-model snapshot, with source references and reasons.

**Execution status: prepared, not yet run.** The repository does not yet contain the exact revised case rows or the corrected 825-model identifier snapshot required by the accepted checkpoint. The template deliberately fails closed; do not populate it from superseded findings or run it against the superseded 2026-09-19 WMI snapshot. Once the corrected snapshot and exact case register are committed, run both validation scripts and retain their outputs as the next evidence checkpoint.

## Agent coordination

- PR #14 was merged on 10 December 2026 (merge commit `3c70858f2b8d7cc48f1b9c970e4a214a5a65e16e`).
- The existing Gemini task remains queued for its reserved model IDs; no completion evidence was present in its task record at this checkpoint. Do not reassign those IDs while queued/claimed/in progress.
- Kiro remains the orchestration agent; no overlapping manufacturer-specific task was found in the active task queue.
- Antigravity remains credit-gated; do not initiate paid resource use.
- The new ChatGPT research work is isolated on this branch and does not modify `main`.

## Next execution order

1. Continue the remaining 23 unprofiled Toyota models, preserving the Batch 003 source evidence and corrected LN147 profile.
2. Continue the 348 unprofiled models across existing batches, prioritizing the remaining Toyota/Nissan/Subaru/Honda/Mazda/Mitsubishi/Suzuki/Isuzu/Daihatsu/Hyundai/Kia records, then the remaining manufacturers in index order.
3. Separately work the 188 unreserved models outside batches; keep the 20 Gemini-reserved IDs untouched and respect Volvo/Fuso namespace holds.
4. Populate the revised audit case register only from the accepted checkpoint's exact case rows and corrected snapshot.
5. Run the manufacturer coverage validator and audit validator; only then prepare independent review/integration handover.

No fitment or production status is inferred from this research work.
