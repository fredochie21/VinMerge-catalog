# Incremental manufacturer evidence checkpoint — 11 December 2026

**Branch:** `research/audit-continuation-2026-12-11`  
**Baseline:** `main` gap ledger at `978db851999e289414340107c7391fdaff506925`  
**Purpose:** additive research checkpoint only; not a production release.

## Cumulative manufacturer-batch position

The manufacturer checkpoint index has been reconciled after this increment:

| Measure | Current |
|---|---:|
| Canonical models | 825 |
| Manufacturers in authoritative gap ledger | 85 |
| Manufacturer batches | 50 |
| Canonical models represented by those batches | 617 |
| Canonical models with at least one profile | 279 |
| Profile records | 301 |
| Canonical models still unprofiled inside those batches | 338 |
| Canonical models outside all existing batches | 208 |
| Gemini reserved model IDs | 20 |
| Outside-batch IDs not reserved by Gemini | 188 |

Arithmetic: 279 + 338 = 617; 20 + 188 = 208. The 20 Gemini reservations remain queued under `task-gemini-20261210T063739Z-ffe45f` and were not reassigned.

## New source-backed profiles added in this increment

| Batch | Canonical model | Scope added | Evidence boundary |
|---|---|---|---|
| 003 Toyota | `TOYOTA_AQUA` | Japan NHP10 launch grades; 1NZ-FXE 1,496 cc hybrid; FF/e-CVT | Does not infer export Prius c identity or fitment |
| 003 Toyota | `TOYOTA_ALLION` | Japan T260 launch grades; NZT260 1NZ-FE and ZRT260/ZRT265 2ZR-FE | Later 3ZR-FAE / 2ZR-FAE updates excluded from launch mapping |
| 004 Nissan | `NISSAN_MAGNITE` | India B4D/HRA0 999 cc variants; MT/AMT/CVT | No chassis/VIN code inferred; destination/grade pairings remain scoped |
| 005 Subaru | `SUBARU_SAMBAR` | Japan S500J/S510J Truck; KF 658 cc; 2WD/AWD; 5MT/4AT | Later Daihatsu-supplied truck only; not legacy Subaru-built Sambar or Van |
| 006 Honda | `HONDA_CIVIC` | Japan 2017 FC1 Sedan L15B and FK7 Hatchback L15C | Type R and non-Japan variants excluded |
| 007 Mazda | `MAZDA_CX_3` | Japan 2015 launch SKYACTIV-D 1.5; FWD/AWD; 6MT/6EC-AT | Later 2.0 petrol and export-market variants excluded |
| 008 Mitsubishi | `MITSUBISHI_ECLIPSE_CROSS` | 4B40 1.498 L 1.5T; market-scoped 6MT/8CVT and 2WD/4WD | 2.2 diesel/8AT not merged into this profile |
| 009 Suzuki | `SUZUKI_JIMNY_SIERRA` | Compact Jimny/Jimny Sierra K15B 1.5; part-time 4WD; 5MT/4AT | Kei Jimny, five-door Jimny and destination grades kept distinct |
| 010 Isuzu | `ISUZU_D_MAX` | TFS40JDR, 4JJ3 2,999 cc diesel, 4x4, 6AT | One official Isuzu exhibit configuration, not a universal export mapping |
| 011 Daihatsu | `DAIHATSU_ROCKY` | Indonesia 1KR-VET 1.0T; FF; D-CVT/5MT | Not generalized to Japan 4WD or other destinations |
| 012 Hyundai | `HYUNDAI_TUCSON` | Australia 2021 NX4 G2.0 / G1.6 T-GDi / D2.0 powertrains | Engine, transmission and drive combinations remain Australia-specific |
| 013 Kia | `KIA_SPORTAGE` | Mauritius 2022 NQ5 1.6T GDI/CRDI; 7DCT | AWD availability recorded only for the petrol variant in that brochure |

All 11 additions are evidence-only and pending review. Eight add the first profile for a previously unprofiled canonical model; three add a new market/period profile to an already-profiled model. They do not change canonical IDs, approved status, production eligibility or part fitment.

## Toyota Batch 003 — preserved correction

The independent Toyota audit remains in `docs/TOYOTA_BATCH003_INDEPENDENT_VALIDATION_2026-12-11.md`. The requested Hilux, Land Cruiser, Prado, Hiace and RAV4 profiles remain scoped to their cited market/period sources.

The LN147 correction is preserved as **5L diesel, 2,985 cc, 2WD Double Cab, manual, 1997-08 to 2004-07**. PartSouq's 1998 Japan EPC entry and Eiken's application catalogue support that assignment, while Toyota's official lineage table explicitly lists 1RZ-E / 1,998 cc against LN147. This is a source conflict, not a proven table-row misalignment. The 5L correction remains visible with human review required; the superseded 1RZ-E assignment is not restored as the accepted configuration.

## Cumulative 825-model status ledger

The authoritative status ledger remains unchanged because these new manufacturer profiles are pending review and have not been accepted into the 14-slice gap ledger:

| Status | Models |
|---|---:|
| Researched (evidence pending review / work in progress) | 661 |
| Partially verified | 0 |
| Fully verified | 0 |
| Integration-ready | 0 |
| Unresearched | 164 |

Do not promote evidence-batch profile counts into verified or integration-ready counts.

## Audit harness status and next actions

- `scripts/validate_audit_checkpoint.py` and `enrichment/research/audit-case-register-2026-12-11.template.json` remain prepared for the 83 WMI exceptions, 78 chassis/frame duplicate groups, confirmed namespace misclassifications and 246 descriptive transmission assignments.
- **The audit validator has not been run.** The accepted exact case rows and corrected 825-model identifier snapshot are still absent from the committed checkpoint. Do not substitute the superseded WMI snapshot or superseded findings.
- A read-only structural reconciliation of the 11 touched manufacturer batches passed: profile-record counts, distinct canonical-model counts, profile IDs contained in batch scope, and unprofiled queues matching `NOT_YET_RESEARCHED` statuses all reconcile to the checkpoint index.
- The all-manufacturer coverage validator has not yet been run across all 50 batch files after these additions. Run `python scripts/validate_manufacturer_batch_coverage.py` from a repository checkout before treating catalogue-wide batch reconciliation as independently passed.
- Continue the remaining unprofiled IDs in manufacturer batches, then the 188 unreserved models outside those batches. Keep Gemini's 20 reserved IDs untouched.
- Keep the canonical LFS master and `main` gap ledger unchanged. No destructive normalization, namespace flattening, automatic fitment, paid research service or production import is authorized by this checkpoint.
