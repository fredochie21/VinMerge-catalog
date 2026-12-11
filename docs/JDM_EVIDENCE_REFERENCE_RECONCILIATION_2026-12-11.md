# JDM evidence-pilot reference reconciliation — 11 December 2026

**Research branch:** `research/audit-continuation-2026-12-11`  
**Source branch:** `enrich/evidence-pilot-jdm-2026-12-06`  
**Validation run:** `48786261828`  
**Status:** source-reference reconciliation passed; semantic claim deduplication remains incomplete.

## Source-payload reconciliation

The read-only validator fetched all 63 source batches from the JDM evidence-pilot branch and compared them to the 825-model crosswalk.

| Check | Result |
|---|---:|
| Source batches read | 63 / 63 |
| Crosswalk profile references | 3,258 |
| Source profile payload records | 3,258 |
| Unique crosswalk profile keys | 3,258 |
| Missing crosswalk references | 0 |
| Orphan source profiles | 0 |
| Canonical-model candidate mismatches | 0 |
| Duplicate profile keys in source corpus | 0 |
| Fitment records | 987 / 987 |
| Maintenance records | 880 / 880 |
| Image candidates | 812 / 812 |

All crosswalk references resolve to their exact source batch and profile key. The source and crosswalk agree on all 3,258 references. No evidence payload was copied to the research branch and no authoritative completion credit was awarded.

## Comparison with current manufacturer batches

The current manufacturer index contains 311 profile records across 51 batches:

- 41 records expose a stable `profile_key`.
- 270 records do not expose a `profile_key`; many use a family/model summary shape with fields such as `model_id`, `family`, `model_codes`, `engine_options` and `source_ids`.
- No duplicate keys were found among keyed manufacturer profiles.
- Exact profile-key overlap between the 3,258 JDM references and keyed manufacturer records is zero.

**Interpretation:** zero exact-key overlap is not proof of zero semantic overlap. The 270 unkeyed manufacturer records cannot be reliably deduplicated by profile key. They require a configuration/claim-level comparison using canonical model, market, model/chassis codes, engine, transmission, drivetrain, production period, source IDs and evidence scope. Family-level summaries must not be promoted to exact configuration records.

## Integration disposition

1. Keep all 3,258 JDM profile payloads on the evidence-pilot branch until the claim-level comparison is complete.
2. Preserve the 825-model crosswalk as reference-only.
3. Normalize stable identifiers for the 270 unkeyed manufacturer records in a separate research-only mapping proposal; do not rewrite existing evidence records in place.
4. For any candidate overlap, compare individual claims and source locators. A shared canonical model ID alone is not a duplicate.
5. Preserve market and exact configuration applicability, source provenance, licence/rights and verification state.
6. Continue to exclude all evidence from customer-facing decoding, specifications, maintenance, parts matching and imagery until the corresponding release gate is passed.

## Reproducibility

Run from a checkout of the research branch after fetching the source branch:

```bash
git fetch --no-tags origin refs/heads/enrich/evidence-pilot-jdm-2026-12-06:refs/remotes/origin/enrich/evidence-pilot-jdm-2026-12-06
python scripts/reconcile_jdm_evidence_references.py
```

The validator is read-only and confirms reference existence, source-batch membership, canonical-model candidate consistency, profile-key uniqueness and aggregate fitment/maintenance/image counts. It does not certify semantic claim equivalence or production eligibility.
