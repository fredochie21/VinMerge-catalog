# 825-model technical field candidate overlay — 11 December 2026

**Validation run:** `48791659997`  
**Candidate overlay artifact:** `16526400708`  
**Candidate matrix artifact:** `16526595414`  
**Status:** research candidate only; authoritative matrix unchanged.

## Non-destructive matrix staging

The generator reads all 63 JDM source batches and the authoritative 825×19 matrix. It creates two artifacts:

1. A source-linked technical field candidate overlay containing the explicit claims and exact batch/profile or record hashes.
2. A candidate copy of the 825-model matrix that preserves every original `status`, `source_refs` and `field_value_count`, adding only `candidate_status`, `candidate_source_refs`, `candidate_value_count` and `candidate_market_scopes`.

Neither artifact changes the authoritative matrix. No candidate is verified or customer-facing.

## Candidate coverage by technical field

| Field | Models | Candidate refs |
|---|---:|---:|
| WMI | 0 | 0 |
| VDS | 0 | 0 |
| VIN position rules | 0 | 0 |
| Chassis/frame identifiers | 40 | 43 |
| Manufacturer model codes | 5 | 5 |
| Engine codes/families | 803 | 1,643 |
| Transmission codes | 0 | 0 |
| Production phase | 209 | 264 |
| Maintenance intervals | 0 | 0 |
| Engine oil | 135 | 146 |
| Transmission fluid | 5 | 5 |
| Differential/transfer fluids | 0 | 0 |
| Coolant | 7 | 7 |
| Brake fluid | 0 | 0 |
| Battery | 1 | 1 |
| Tyres | 723 | 723 |
| Wheels | 403 | 403 |
| Rights-cleared imagery | 0 | 0 |
| OEM parts evidence | 820 | 982 |

## Source-record reconciliation

| Source set | Records read | Mapped to canonical model |
|---|---:|---:|
| Fitment evidence | 987 | 987 |
| Technical/maintenance evidence | 880 | 880 |
| Image candidates | 812 | 812 |

The 982 OEM-part candidate references are records with recognized part-number evidence. The remaining fitment records are still preserved in the source corpus; they are not silently discarded or treated as absent fitment.

The 880 technical/maintenance records resolve to these source categories:

- 403 tyre/wheel approvals;
- 320 tyre-size references;
- 136 engine-oil refill references;
- 9 engine-oil capacity references;
- 6 coolant capacity references;
- 1 total cooling-system capacity reference;
- 4 manual-transmission capacity references;
- 1 battery capacity reference.

These are not 880 scheduled service intervals. No maintenance interval field was populated. The source set contains technical capacity and fitment-related facts that are now mapped to the appropriate candidate fields.

## Important limitations

- No explicit WMI, VDS or VIN-position-rule evidence was present in the JDM profiles reviewed.
- No independently identified transmission-code claims were present; descriptive gearbox labels were deliberately excluded.
- No differential/transfer-fluid or brake-fluid claims were mapped.
- Only one battery-capacity record was mapped.
- All 812 image candidates are mapped to canonical models, but none meets the combined rights-cleared and verified condition. They remain unpublished candidates.
- Market and configuration applicability remain attached to each evidence reference and must be reviewed before promotion.

## Promotion policy

Do not replace the authoritative field matrix with either artifact. Review each source claim against exact market, production period, model/chassis code, engine, transmission and grade. Only after independent verification should selected claims be promoted into the authoritative matrix. The production identifier gate remains blocking until the case-level source references and namespace corrections are independently approved.


## Candidate matrix artifact

The non-destructive candidate matrix is retained as Actions artifact `16526595414` from run `48791659997`. It contains all 825 models and 19 fields. It preserves the authoritative matrix's original `status`, `source_refs` and `field_value_count` unchanged, adding only candidate references, counts and market scopes. It is a staging artifact and must not replace the authoritative matrix.


## Provenance, reuse and rights status

The latest overlay retains the source locator and review state for each evidence item, rather than treating the existence of a part number, maintenance fact or image URL as approval.

| Evidence class | Source records | Current status |
|---|---:|---|
| Fitment | 987 | All `PENDING_REVIEW`; commercial reuse `NOT_ASSESSED`; zero production-eligible |
| Technical/maintenance | 880 | All `PENDING_REVIEW`; all 880 mapped to a canonical model and an explicit technical field |
| Image candidates | 812 | All `PENDING_REVIEW`; zero ingested; zero production-eligible; zero rights-cleared and verified |

Image metadata is retained:
- Creator present: 812/812.
- License string present: 812/812.
- License URL present: 758/812.
- Source page present: 812/812.
- Source-license status explicitly `DOCUMENTED`: 27/812; unspecified: 785/812.
- Image hash present: 0/812.

A license string such as CC BY-SA or CC0 is not treated as a verified permission decision. Each asset still requires licence-version validation, source-page confirmation, commercial-use review, attribution requirements, image hash/asset verification and exact configuration-match review. No image is published or ingested by this process.

Fitment evidence also preserves `source_id`, `source_locator`, commercial reuse status, status, production eligibility, brand, category and model/engine/frame scope. Maintenance records preserve their source IDs/locators, category, condition, market and review status. These fields remain linked to the source record hash.
