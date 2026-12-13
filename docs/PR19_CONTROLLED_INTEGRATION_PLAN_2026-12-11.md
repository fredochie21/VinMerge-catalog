# PR #19 controlled integration plan — 11 December 2026

**PR:** [#19](https://github.com/fredochie21/VinMerge-catalog/pull/19)  
**Base:** `main` at `978db851999e289414340107c7391fdaff506925`  
**Head:** `research/audit-continuation-2026-12-11` at `d6cca4e31de4b7b509aa194c360b9bc2d7107880`  
**Common merge base:** `63c7f49c26a0af00dc78821bae289293c2e4078c`  
**Divergence:** 222 commits ahead / 38 behind.  
**PR state:** open, draft, not merged.

## File-level comparison

Comparing both branches from the common merge base:

- `main`: 20 changed paths.
- Research branch: 77 changed paths.
- Overlapping changed paths: 1.
- The only overlap is `.github/workflows/gap-ledger-report.yml`; its blob SHA is identical on both branches (`a349d08794891d4159a4311e9a27a4a95cc170a4`). No current content conflict is present on that path.

The 38 commits behind main include two compensating documentation-only commits caused by a research note being briefly created on main and immediately deleted. The current main tree is restored; no catalogue, schema, application or production workflow content was changed by that incident. The two commits remain in history and are included in the behind count.

## Upstream changes that must be preserved

The newer main branch contains additive work not present in the research branch, including:

- New workflow contracts: `multi-agent-orchestration-ci.yml`, `parts-reference-contract-ci.yml`, `phase2-model-enrichment.yml`, and updates to `visual-ingestion-ci.yml`.
- Parts Product Master documentation and schemas: `PARTS_PRODUCT_MASTER_AND_IMAGE_LINKING.md`, `vinmerge-part-fitment.schema.json`, `vinmerge-part-number-reference.schema.json`, `vinmerge-parts-product.schema.json`.
- Research and learning contracts: `VINMERGE_CONTINUOUS_LEARNING_ARCHITECTURE.md`, `research-case.schema.json`, `learning-event.schema.json`.
- An 825-model Phase 2 research enrichment file and its generator/validation scripts.
- Synthetic parts examples and enrichment README.

These additions are upstream-owned and must not be overwritten by PR #19. The Phase 2 JSON is a separate research dataset; compare it against the 825-model LFS baseline and the current evidence ledgers before any future import. Parts schemas remain the source of truth for future DDS parts/product contracts.

## Controlled integration sequence

1. Keep PR #19 draft. Do not merge or perform a wholesale branch merge.
2. Fetch latest `main` and record the new base SHA before preparing any integration branch.
3. Re-run both compare directions from the new merge base. Verify all overlapping paths and inspect content, not just filenames.
4. Integrate the research-only audit validator fix and read-only JDM reconciliation scripts as discrete commits after review. Keep the technical-field candidate overlay separate from the authoritative matrix until each field mapping is approved.
5. Add research manifests and audit reports as documentation-only changes; preserve the upstream architecture and parts schema documents.
6. Keep manufacturer evidence batches, the 3,258 JDM reference corpus, fitment/maintenance/image candidates and exception registers research-only. Do not copy source payloads into the LFS master or create automatic fitment.
7. Resolve all 270 unkeyed manufacturer profile records through claim-level comparison. Use derived hashes only as immutable record references; do not replace original source keys or mutate the records.
8. Complete the provenance-bearing identifier case register, confirm namespace destination fields, and obtain independent audit approval before any decoding-related release.
9. Re-run the full research workflow and the upstream parts-reference, Phase 2 and visual-ingestion contract workflows on the integration branch.
10. Only after all gates pass, request review for a narrowly scoped PR. Do not merge PR #19 in its current broad, divergent form.

## Release boundary

The research branch is not production-ready. The LFS snapshot audit aggregates now reproduce, but the exact case register still lacks per-case source references and reviewer sign-off. The 825-model technical matrix still has only two models with field evidence (42 direct field values across 15 fields); JDM references have not yet been mapped into that authoritative matrix. Customer-facing decoding, specifications, maintenance, fitment and imagery remain gated.


## Subsequent research-only updates

After the initial file-level comparison snapshot at `d6cca4e31de4b7b509aa194c360b9bc2d7107880`, additional research-only commits added the technical candidate overlay, candidate matrix generator and release manifest updates. Current PR head is `d9acd2774723d4d65915f86778c32375448966f4`; current divergence is 234 ahead / 38 behind main. The merge-base comparison still reports one overlapping path, whose current blob remains identical on both branches. Re-run the comparison after fetching the latest main before any integration action.
