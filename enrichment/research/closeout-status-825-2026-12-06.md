# VinMerge 825 model research: evidence checkpoint
Date: 2026-12-07. **Research-only; not production release.**

The frozen master LFS pointer and Phase 1 baseline ID set are unchanged. Reconciled all 60 evidence batches, including previously unindexed batches 57–59 and new batch 60. All counts are model-level discovery, not complete variants or approved applications.

| Gate | Model coverage | Missing discovery | Approved |
|---|---:|---:|---:|
| Scoped technical configuration | 825/825 | 0 | 0 |
| Scoped fitment application | 825/825 | 0 | 0 |
| Licensed image candidate metadata | 486/825 | 339 | 0 |
| Scoped maintenance reference | 804/825 | 21 | 0 |
| Production release | 0/825 | — | 0 |

Fitment records: 987; maintenance records: 859; image candidates: 486. The 780 continuation queue is reconciled against current counts. No master content, runtime import, or DDS deployment changed.

## Outstanding maintenance discovery IDs
- ASHOK_LEYLAND_CAPTAIN
- CHERY_ARRIZO_5
- DAEWOO_CIELO_RACER
- DAEWOO_TACUMA_REZZO
- FAW_J6
- FOTON_TOANO
- GEELY_AZKARRA
- GEELY_GX3_PRO
- GWM_WINGLE_6
- HINO_LIESSE
- JAC_N_SERIES
- JMC_CONQUER
- MAHINDRA_BOLERO_PICKUP
- NISSAN_DIESEL_UD_BIG_THUMB
- NISSAN_DIESEL_UD_CONDOR
- NISSAN_DIESEL_UD_QUON
- OMODA_C7
- RENAULT_SANDERO
- SCANIA_G_SERIES
- UD_TRUCKS_KAZET
- UD_TRUCKS_KUZER

## Release gates
- Confirm identity, variant, build date, frame/engine/market and exact VIN applicability before publication. Resolve overlapping IDs rather than automatically merging aliases.
- Fitment: manufacturer-level corroboration, applicability, exclusions, commercial data rights and review. A filter application does not establish broad fitment.
- Images: candidate identity/generation, actual asset, quality, rights, attribution and commercial-use review. No hotlinks or unapproved substitution.
- Maintenance: model-specific reference is not a complete service record; validate exact engine/transmission, axle, tyre placard and source rights. Do not infer quantities or approve substitutions.
- All records remain review-only. DDS #34 first; #35 follows reviewed #34 merge. No research branch merge into DDS or production import without review and explicit release approval.

Reproduce: `python scripts/validate_research_coverage.py` in a complete checkout; in this exercise the structural checks were independently reimplemented over all actual batch files, the Phase 1 ID set and unchanged LFS pointer. LFS payload not re-downloaded and source claims not independently reviewed for commercial release.
