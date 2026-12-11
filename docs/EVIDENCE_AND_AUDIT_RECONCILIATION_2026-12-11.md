# VINMERGE continuation: evidence and audit reconciliation checkpoint
Date: 2026-12-11
Branch: `research/audit-continuation-2026-12-11`
Status: research-only; no production promotion or integration merge.

## Authoritative manufacturer checkpoint
The index at `orchestration/ledger/manufacturer_research_checkpoint_index_2026-12-11.json` remains the accepted baseline:
- 825 canonical models; 50 indexed manufacturer batches.
- 280 canonical models with profiles; 302 profile records.
- 337 unprofiled models inside indexed batches.
- 208 models outside indexed batches; 20 reserved for Gemini; 188 outside-batch models unreserved.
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

## Unindexed branch artifact
The current research branch tree also contains `enrichment/research/iveco-export-configurations-batch-053-2026-12-11.json` for five canonical Iveco models. It is not listed in the 50-batch manufacturer index. Do not silently count it in the index or progress totals; reconcile its profile count, canonical scope and provenance, then update the index and run the validator as one controlled checkpoint.

## Identifier-audit recovery
Recovered from the Library:
- Read-only test script `vinmerge_catalogue_audit_tests.py`, committed to this branch as `scripts/validate_identifier_audit_snapshot.py`.
- Toyota Batch 003 evidence checkpoint, including the corrected exact configuration `LN147-PRMDS = 5L diesel, 2,985 cc, 2WD, 5MT, Double Cab`; the prior LN147=1RZ-E assignment is withdrawn for that exact configuration. The historical Toyota lineage table anomaly and three exact catalogue corroborations are retained in the evidence file.
- The recovered test script's namespace exception set contains 15 value assignments across four model/field contexts. It checks the accepted aggregates: 83 WMI-routing occurrences (JT=38, 4T=38, ZACC=7), 78 duplicate chassis/frame groups, 15 namespace values, and 246 descriptive transmission assignments across 116 models.

The read-only test script was executed locally against the recovered Library copy of the 2026-09-15 master JSON and passed those aggregate checks. However, the recovered file's computed SHA-256 is `2b88c1da93a8f54bfd18308511523cd3cac018ee22a3a106a8b7a32b13ed93c0`, which does **not** match the repository's authoritative LFS object SHA `21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969`. It is therefore a passing recovery fixture, not proof that the exact accepted corrected snapshot was recovered or validated.

The branch's `audit-case-register-2026-12-11.template.json` is still template-only and has empty exact case arrays. The existing `scripts/validate_audit_checkpoint.py` fails closed until the exact 83 WMI rows, 78 duplicate groups, 15 namespace case rows and 246 descriptive-transmission rows (with reasons and source references) are recovered from the accepted corrected snapshot. Do not synthesize source references or use the superseded Phase 1 snapshot to fill this gap.

## Field-level completion tracking
Added `orchestration/ledger/field_completion_matrix_825_2026-12-11.json`:
- all 825 canonical model IDs;
- 19 separately tracked fields (WMI, VDS, VIN position rules, chassis/frame, model/type codes, engine/transmission codes, production phase, maintenance intervals, engine oil, transmission fluid, differential/transfer fluids, coolant, brake fluid, batteries, tyres, wheels, imagery rights and OEM parts evidence);
- 15,675 model-field slots.
Statuses are inherited from the existing 14-slice progress ledger and are explicitly labelled as slice-level only. Empty source-reference arrays and zero field-value counts prevent false field-level completion claims.

## Branch divergence
At the latest compare:
- research branch vs main: 163 commits ahead, 36 behind; merge base `63c7f49c26a0af00dc78821bae289293c2e4078c`.
- research branch vs JDM evidence-pilot: 169 ahead, 172 behind.
No merge, rebase, force-push, main-branch change or production change was performed. Divergence requires a file-level, provenance-aware integration review; do not merge either branch wholesale.

## Validation execution status
The recovered audit aggregate test passed locally against the non-authoritative Library copy. The existing GitHub Actions workflow `VINMERGE Visual Ingestion CI` was triggered by branch commits; it is not the manufacturer-coverage or corrected-audit validator. The `multi-agent-orchestration-ci.yml` workflow is restricted to `kiro/**` pushes and was not run for this research branch. The actual manufacturer-wide Python validator and the fail-closed revised audit validator have not yet been executed against a complete checkout of the authoritative branch plus its exact LFS snapshot and exact case register.
