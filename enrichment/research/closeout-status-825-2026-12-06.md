# VinMerge 825 model research: evidence checkpoint
Date: 2026-12-06. **Research-only; not production release.**

The frozen model master is unchanged. The 51 research batches are reconciled to the original 825 unique model IDs, across 85 makes. All models have at least one source-documented configuration and at least one part-application evidence record. Neither metric establishes exhaustive variant or VIN compatibility.

| Gate | Model coverage | Missing discovery | Approved |
|---|---:|---:|---:|
| Scoped technical configuration | 825/825 | 0 | 0 |
| Scoped fitment application | 825/825 | 0 | 0 |
| Licensed image candidate metadata | 477/825 | 348 | 0 |
| Scoped maintenance reference | 542/825 | 283 | 0 |
| Production release | 0/825 | — | 0 |

Fitment records: 987. Maintenance records: 597. Image candidates: 477. Priority 1: 319 models, 250 image candidates and 276 maintenance references by model. Priority 2: 506 models, 227 image candidates and 266 maintenance references by model.

The 780-model continuation queue contains 780 source-documented configuration and fitment models, 441 image candidates by model, and 498 maintenance references by model. The original pilot and continuation queue are disjoint.

## Remaining release work

- Technical: resolve build dates, frame / engine / market / trim and identifier conflicts; verify actual VIN-level coverage before publication. A source-documented partial profile is not a complete specification.
- Fitment: corroborate distributor/secondary evidence, validate manufacturer part numbers and application constraints, assess data reuse terms, and approve only scoped matching. Do not treat a single filter application as complete per-model fitment.
- Imagery: 348 models lack candidate metadata. For all 825, review exact image identity, generation and variant, actual asset availability and quality, copyright holder/attribution requirements and intended reuse. Commons rate limiting interrupted the latest candidate-collection batch; respect provider cooldown. No stock-photo or generated-image substitution is approved.
- Maintenance: 283 models lack reference evidence. For each candidate, confirm the document is applicable to the exact vehicle, axle or engine as relevant, and distinguish supplier estimates from OEM instructions. Do not infer service quantities, tyre substitution, or intervals.
- Release: preserve the existing NOT_APPROVED and PENDING_REVIEW gates until independent evidence review and commercial-use decisions are recorded.

## Reproduction and reconciliation

Run `python scripts/validate_research_coverage.py` from the repository root to check baseline ID set, batch identity and provenance links, review-only flags and all coverage totals. Use the accompanying coverage index for per-model discovery and the 780 completion queue for the remaining model-level work. This validation is structural, not an independent audit of every source claim or legal approval.
