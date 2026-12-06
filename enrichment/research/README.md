# 825-model evidence enrichment workstream

This is an additive, review-only research layer for the frozen master. It is not a new vehicle catalog or a DDS runtime feed.

## What is tracked

- `coverage-index-825.json`: all 825 canonical IDs reconciled against the Phase 1 identifier audit and Phase 2 discovery snapshot in draft PR #9.
- `jdm-evidence-2026-12-06-001.json`: first four JDM configurations.
- `master-evidence-2026-12-06-002.json`: second batch, 14 model IDs (12 scoped configurations and two alias-only findings).

The 295 historical discovery matches are not verified vehicle identifiers. All 5,775 historical detailed slices were planned, not completed. Current counts reflect evidence collected in the two new batches only.

## Continue a batch

1. Select the next incomplete canonical IDs from the index, prioritizing rollout vehicle families while ensuring remaining makes are not excluded.
2. Identify the exact market, variant, engine, body, drivetrain, transmission, and applicable production window using manufacturer/authorized source evidence. Never infer exact build date from a frame prefix.
3. Record factual claims separately with URL, precise source location, date, scope and unresolved fields. Capture explicit conflicts rather than overwriting.
4. Record actual part/application evidence with exact chassis and engine constraints, production interval, positions, exclusions and OE/manufacturer references. A shared engine or part number is not blanket compatibility. Open-ended historical application listings require current rechecking. Do not activate safety-critical fitment without independent review.
5. Record candidate vehicle photographs with exact grade/facelift scope, source page, creator, license and obligations. Before approval, review actual image, privacy and other rights, confirm identity, acquire authorized file, compute hash and ingest using the existing visual pipeline. Do not apply a trim photo to unidentified grades.
6. Review commercial rights for technical data, parts catalogs and imagery. Public accessibility is not bulk reuse permission. Do not copy catalog databases, full source documents, or private serials (repository is currently public).
7. Save a new uniquely identified `*-evidence-*.json` research batch with the same baseline hash, source references, profiles, fitments, images and review-only flags. Use canonical model IDs, unique profile keys and explicit scope. Update index using `python scripts/validate_research_coverage.py --write`; then validate with `python scripts/validate_research_coverage.py`.
8. Map accepted data to existing VinMerge identifier, parts/fitment and visual contracts. Keep technical maintenance evidence review separate until the appropriate existing contract is available. No direct DDS integration or master replacement without release approval.

## Acceptance

Coverage must report distinct canonical IDs, configurations, evidence records, approved images and actual release approval separately. A model with one documented configuration is not a complete model. Source documentation, commercial usage permission, identity reconciliation and review approval are independent gates.

Do not merge the research branch into DDS or modify the authoritative LFS master. Resolve the HONDA_FIT_SHUTTLE/HONDA_SHUTTLE overlap and other ambiguous IDs before automatic matching. This index does not override the separate existing draft PRs.

## Validation

Initial reconciliation checked 825 unique IDs in both prior datasets, no missing/extra IDs, the master LFS pointer and both new batches. The validator was run locally against the actual index and batches plus the baseline ID/make/status projection; duplicate IDs, unauthorized promotion and stale counts were rejected. The full LFS payload was not downloaded in this exercise; its existing pointer is unchanged. Run validation against a complete checked-out repository before any release.
