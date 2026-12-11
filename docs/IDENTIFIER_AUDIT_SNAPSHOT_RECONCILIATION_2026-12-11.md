# Identifier audit and snapshot reconciliation — 11 December 2026

**Research branch:** `research/audit-continuation-2026-12-11`  
**Repository LFS baseline:** `catalog/VINMERGE_East_Africa_MASTER_CATALOG_825_CUMULATIVE_AI_IMAGE_PUBLIC_ENRICHMENT_2026-09-15.json`  
**Audit validation run:** `48786961209`  
**Exception-register generation run:** `48787435845`

## Library master versus repository LFS

The Library copy and the actual repository LFS object were materialized independently and compared structurally.

| Measure | Library master | Repository LFS |
|---|---:|---:|
| Bytes | 6,114,256 | 6,266,755 |
| Raw SHA-256 | `2b88c1da93a8f54bfd18308511523cd3cac018ee22a3a106a8b7a32b13ed93c0` | `21a46da56c155f904be93b2062c09a2df2a667b307efd98c16862fe50faf0969` |
| Manufacturers | 85 | 85 |
| Canonical models | 825 | 825 |
| Parsed JSON equality | identical | identical |

The two JSON files parse to identical objects. A flattened comparison across all top-level sections and all 825 model records found **97,524 leaf values and zero field-level differences**. Both serialize to the same canonical JSON SHA-256:

`599cad7a92c0cc4dfc93bd11fc20af24563f6278ab5139403f74ead9760cdee0`

The different raw hashes and file sizes are serialization differences only. Do not replace the LFS object with the Library copy; the repository LFS object remains the authoritative byte-level baseline.

## Transmission audit discrepancy resolved

The older Library audit test used correctly escaped regular expressions for generic transmission labels and speed descriptions. The newer repository validator contained double-escaped patterns, causing it to miss valid descriptive labels.

The validator was corrected; no catalogue values were changed. The actual LFS baseline now reproduces the accepted counts:

| Exception class | Validated count |
|---|---:|
| Non-three-character WMI-routing occurrences | 83 across 45 models |
| Duplicate chassis/frame identifier groups | 78 |
| Confirmed namespace exception values | 15 across four model/field contexts |
| Descriptive transmission assignments | 246 across 116 models |

The prior 56 transmission result was a validator defect, not a catalogue discrepancy.

## Exact research exception register

A read-only generator, `scripts/generate_identifier_audit_register.py`, now creates exact exception rows from the actual LFS snapshot. The generated register is retained as short-lived GitHub Actions artifact **16523976878** from run **48787435845**.

It contains:
- 83 exact WMI-routing rows;
- 78 exact repeated chassis/frame groups and their canonical model IDs;
- 15 confirmed namespace misclassification tuples;
- 246 descriptive transmission assignments.

The register is explicitly **research-only**. The baseline's per-model `identifier_evidence` arrays do not contain case-level citations for these exceptions. Accordingly, all 422 case/group provenance slots remain unreferenced, and no source references have been invented. The expected destination namespace for the 15 namespace cases is also left unresolved rather than guessed.

## Separate validation and release status

- Research structural audit: **PASS** — all accepted aggregates reproduce against the repository LFS snapshot.
- Exact research exception rows: **GENERATED** — 422 exception/group entries are represented.
- Provenance-complete audit case register: **BLOCKED** — case-level source references and independent review are still required.
- Production identifier release gate: **BLOCKED** — no customer-facing VIN/chassis decoding promotion is authorized until provenance and namespace destinations are resolved and independently reviewed.

The existing `audit-case-register-2026-12-11.template.json` remains a fail-closed production gate. The generated research register does not override it.

## Safety and integration

No identifier normalization, catalogue mutation, fitment creation or production promotion was performed. The master LFS object and `main` catalogue data remain unchanged. Continue to preserve the LN147 source conflict and the Gemini 20-model reservation.
