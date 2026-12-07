# VinMerge 825 model research: evidence checkpoint
Date: 2026-12-07. **Research-only; not production release.**

The frozen master LFS pointer and Phase 1 baseline ID set are unchanged. Reconciled all 62 evidence batches, including previously unindexed batches 57–59 and new batches 60–62. All counts are model-level discovery, not complete variants or approved applications.

| Gate | Model coverage | Missing discovery | Approved |
|---|---:|---:|---:|
| Scoped technical configuration | 825/825 | 0 | 0 |
| Scoped fitment application | 825/825 | 0 | 0 |
| Licensed image candidate metadata | 541/825 | 284 | 0 |
| Scoped maintenance reference | 825/825 | 0 | 0 |
| Production release | 0/825 | — | 0 |

Fitment records: 987; maintenance records: 880; image candidates: 541. The 780 continuation queue is reconciled against current counts. No master content, runtime import, or DDS deployment changed.

## Maintenance discovery completed at model-ID level
All 825 now have at least one scoped candidate. A candidate (including used-listing, secondary or wheel-approval data) is not an approved maintenance specification. All 825 remain subject to configuration-specific corroboration and rights review. The Big Thumb listing reports an unusual size and is explicitly quarantined pending corroboration.

## Image discovery
Batch 62 contributes 55 file-page candidates for high-priority model IDs, with file-specific creator/license metadata but no asset acquisition or visual inspection. Remaining missing candidates: 284, of which 5 are priority-one. No image is production-approved.

## Release gates
- Confirm identity, variant, build date, frame/engine/market and exact VIN applicability before publication. Resolve overlapping IDs rather than automatically merging aliases.
- Fitment: manufacturer-level corroboration, applicability, exclusions, commercial data rights and review. A filter application does not establish broad fitment.
- Images: candidate identity/generation, actual asset, quality, rights, attribution and commercial-use review. No hotlinks or unapproved substitution.
- Maintenance: model-specific reference is not a complete service record; validate exact engine/transmission, axle, tyre placard and source rights. Do not infer quantities or approve substitutions.
- All records remain review-only. DDS #34 first; #35 follows reviewed #34 merge. No research branch merge into DDS or production import without review and explicit release approval.

Reproduce: `python scripts/validate_research_coverage.py` in a complete checkout; in this exercise the structural checks were independently reimplemented over all actual batch files, the Phase 1 ID set and unchanged LFS pointer. LFS payload not re-downloaded and source claims not independently reviewed for commercial release.
