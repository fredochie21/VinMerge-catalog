# VINMERGE continuation: evidence and audit reconciliation checkpoint
Date: 2026-12-11
Branch: `research/audit-continuation-2026-12-11`
Status: research-only; no production promotion or integration merge.

## Authoritative manufacturer checkpoint
The index at `orchestration/ledger/manufacturer_research_checkpoint_index_2026-12-11.json` remains the accepted baseline:
- 825 canonical models; 51 indexed manufacturer batches, after reconciling IVECO batch 053.
- 285 canonical models with profiles; 311 profile records.
- 337 unprofiled models inside indexed batches.
- 203 models outside indexed batches; 20 reserved for Gemini; 183 outside-batch models unreserved.
- Gemini task `task-gemini-20261210T063739Z-ffe45f` remains queued, with no claim, completion, evidence branch/commit or output artifact. Reservation must not be reassigned.

## JDM evidence-pilot branch discovered
The separate branch `enrich/evidence-pilot-jdm-2026-12-06` is at commit `8f73f34459d52c6fc92fa698b2dd3cc33aaa4754`.
Its committed `enrichment/research/coverage-index-825.json` (blob `8783d6cdb801ad2c04cf20758739651f8d434209`) references 63 committed evidence batches and reports:
- 825/825 model IDs with source-documented configuration evidence.
- 825/825 with some fitment evidence; 987 fitment records.
- 825/825 with maintenance evidence; 880 maintenance records.
- 812 image candidates.
- 0 release-approved models; all data remains review-only.
The evidence-pilot branch uses the same stated baseline LFS SHA-256 `21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969`.

No JDM evidence files have been copied into this research branch. This avoids overwriting or double-counting; the 63-batch evidence manifest remains an independent committed source. Exact profile-key/claim-level deduplication against the 50 indexed manufacturer batches is not yet certified and must precede any import. Canonical-model coverage overlap is not itself proof of duplicate evidence.


## Toyota Batch 003 cross-branch evidence crosswalk
Added `enrichment/research/jdm-toyota-batch003-evidence-crosswalk-2026-12-11.json`. All 21 Toyota models still marked unprofiled in the authoritative Batch 003 have existing JDM evidence-pilot references: each has at least one documented configuration, fitment evidence, maintenance evidence and image candidate in the committed 63-batch source corpus. The crosswalk stores only canonical model IDs, profile keys, batch IDs, scope labels and coverage counts. It copies **zero** profile payloads and does not increment authoritative Toyota profile counts. This is a safe reference-only reconciliation; later import still requires claim-level review, market/configuration comparison and rights checks.

## Unindexed branch artifact
The repository-wide validator identified IVECO batch 053 as a valid additional manufacturer batch covering all five canonical Iveco models with five profile records. The manufacturer index is now updated to 51 batches, 622 canonical models in batches, 285 profiled models, 307 profile records, 337 unprofiled batched models, 203 unbatched models and 183 unreserved outside-batch models.

## Identifier-audit recovery
Recovered from the Library:
- Read-only test script `vinmerge_catalogue_audit_tests.py`, committed to this branch as `scripts/validate_identifier_audit_snapshot.py`.
- Toyota Batch 003 evidence checkpoint, including the corrected exact configuration `LN147-PRMDS = 5L diesel, 2,985 cc, 2WD, 5MT, Double Cab`; the prior LN147=1RZ-E assignment is withdrawn for that exact configuration. The historical Toyota lineage table anomaly and three exact catalogue corroborations are retained in the evidence file.
- The recovered test script's namespace exception set contains 15 value assignments across four model/field contexts. It checks the accepted aggregates: 83 WMI-routing occurrences (JT=38, 4T=38, ZACC=7), 78 duplicate chassis/frame groups, 15 namespace values, and 246 descriptive transmission assignments across 116 models.

The read-only test script was executed locally against the recovered Library copy of the 2026-09-15 master JSON and passed the accepted aggregate checks. However, that Library copy's computed SHA-256 is `2b88c1da93a8f54bfd18308511523cd3cac018ee22a3a106a8b7a32b13ed93c0`, which does **not** match the repository's authoritative LFS object SHA `21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969`. The exact accepted corrected snapshot is therefore not recovered by that Library copy.

The branch's `audit-case-register-2026-12-11.template.json` is still template-only and has empty exact case arrays. The existing `scripts/validate_audit_checkpoint.py` fails closed until the exact 83 WMI rows, 78 duplicate groups, 15 namespace case rows and 246 descriptive-transmission rows (with reasons and source references) are recovered from the accepted corrected snapshot. Do not synthesize source references or use the superseded Phase 1 snapshot to fill this gap.


## Progress-ledger metric distinction
A separate saved Library checkpoint, `vinmerge_825_progress_ledger_checkpoint.json`, reports 673 models as `researched` and 152 as `not_researched`, but defines `researched` only as the presence of one or more baseline `identifier_evidence` entries; it explicitly leaves all 825 pending review, with zero fully verified or integration-ready. The current branch progress ledger reports 661 researched and 164 unresearched under its slice-based status rules. These are different measures and must not be added, substituted or presented as verification. The 19-field matrix is tied to the current branch progress ledger; the JDM crosswalk separately records committed external evidence availability.

## Field-level completion tracking
Added `orchestration/ledger/field_completion_matrix_825_2026-12-11.json`:
- all 825 canonical model IDs;
- 19 separately tracked fields (WMI, VDS, VIN position rules, chassis/frame, model/type codes, engine/transmission codes, production phase, maintenance intervals, engine oil, transmission fluid, differential/transfer fluids, coolant, brake fluid, batteries, tyres, wheels, imagery rights and OEM parts evidence);
- 15,675 model-field slots.
Statuses are inherited from the existing 14-slice progress ledger and are explicitly labelled as slice-level only. Empty source-reference arrays and zero field-value counts prevent false field-level completion claims.


## Technical enrichment advanced concurrently with model coverage
Added `enrichment/research/mazda-technical-maintenance-batch-007-2026-12-11.json` and updated the 825-model field matrix with 42 source-backed field values across 15 model-field slots for two existing Mazda profiles:
- **CX-8 KG / Japan:** engine-specific oil intervals and grades/capacities for PY-VPS (2.5 petrol), PY-VPTS (2.5T petrol) and SH-VPTS (2.2 diesel); ATF FZ capacities; AWD SG1 differential/transfer data; brake-fluid and coolant intervals/capacities; air/fuel filter service intervals; JP tyre/wheel sizes, pressures, rotation interval and wheel-nut torque.
- **Biante CC / Japan:** five battery configurations covering LF-VD 2WD/4WD, LF-VDS main and auxiliary batteries, and L3-VE; model-manual oil grades/interval/capacity, 2WD/4WD-specific ATF, engine/rear-heater-specific coolant capacities, engine-specific fuel and tank capacity, and two tyre/wheel packages with pressures and 5,000 km rotation.
All values remain `EVIDENCE_AVAILABLE_PENDING_MARKET_REVIEW`; JP service data is not assumed to apply to Kenyan or East African imports without exact vehicle/market validation. No battery interchange, OEM part fitment or production eligibility is inferred. The workflow now validates these field-level source references and review-only controls.

## Branch divergence
At the latest compare:
- research branch vs main: 195 commits ahead, 36 behind; merge base `63c7f49c26a0af00dc78821bae289293c2e4078c`.
- research branch vs JDM evidence-pilot: 201 ahead, 172 behind; merge base `d001ed91b2f6eb7acc5916c53486adf6a35f2340`.
No merge, rebase, force-push, main-branch change or production change was performed. Divergence requires a file-level, provenance-aware integration review; do not merge either branch wholesale.

## Validation execution status
A dedicated GitHub Actions workflow `.github/workflows/research-validation.yml` now checks out the branch with Git LFS enabled and runs both repository-wide validators. Run `48783191988` completed the expanded branch checks successfully: JSON parsing passed; manufacturer-index/crosswalk/field-matrix reconciliation passed; the repository-wide manufacturer validator **PASS** with 51 batches, 622 models in batches, 285 profiled models, 311 profile records, 337 unprofiled batched models, 203 unbatched models and 34 unbatched manufacturers; 825 x 19 field tracking slots passed; 15 model-field slots/42 field values are source-backed and remain pending market review; the Mazda CX-8/Biante technical overlay passed its source and scope checks; and the 825-model JDM crosswalk validated against 63 committed evidence batches with no payload copies or completion credits. The identifier aggregate validator ran against the actual LFS object (SHA-256 `21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969`). It confirmed the WMI distribution (83 across 45 models), 78 duplicate groups and 15 namespace values, but found only **56** descriptive transmission assignments across **50** models—not the accepted 246 across 116 models. The run therefore failed closed at the transmission assertion. The Library recovery fixture's 246-count pass does not transfer to the authoritative LFS object. This confirms the exact accepted corrected snapshot is a separate, still-unrecovered artifact; the old 2026-09-15 master must not be substituted. The fail-closed revised audit register validator remains blocked until the exact accepted case rows and corrected snapshot pointer are recovered.


## Additional Toyota export-market coverage
Toyota Batch 003 now includes two additional destination-specific configuration profiles: Land Cruiser 200 Series (GRJ200/UZJ200/URJ200/URJ202/VDJ200 with GCC, Europe/South Africa, Australia and General Countries destination semantics) and Hiace H200 (South Africa, GCC, Australia, Thailand and General Countries model-code/transmission examples). These supplement, and do not overwrite, the existing Hilux, Land Cruiser 70/100/300, Prado 90/120/150, Hiace H200/H300 and RAV4 XA30/XA40/XA50 profiles. Toyota Batch 003 now has 29 profiles; repository-wide profile records increase to 309 while profiled canonical models remain 285.


## Additional Toyota 250/H300 configurations
Toyota Batch 003 now adds the Japan-launch Land Cruiser Prado 250 configuration (1GD-FTV 2.8 diesel/Direct Shift-8AT and 2TR-FE 2.7 petrol/6 Super ECT) and a destination-specific Hiace H300 model-code matrix (1GD-FTV/7GR-FKS, RC60J 6MT/AC60E 6AT, Australia/GCC/Thailand/New Zealand/General examples). The Land Cruiser 200 destination code `C` for China is also recorded. Toyota Batch 003 now contains 31 configuration profiles and the repository-wide profile-record total is 311; canonical profiled models remain 285 because these are additional configurations for already-profiled model families.
