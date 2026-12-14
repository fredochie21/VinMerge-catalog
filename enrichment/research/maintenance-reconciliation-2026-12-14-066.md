# Maintenance evidence reconciliation and Batch 066

- Date: 2026-12-14
- Branch: `opencode/evidence-enrichment-batch-065`
- Base commit: `8361d6a` (`feat(research): add Batch 065 OEM Toyota maintenance references`)
- New batch: `enrichment/research/master-evidence-2026-12-14-066.json`
- Scope: review-only research. No frozen master, production index, DDS repository or deployment was modified.

## 1. What was reconciled

All maintenance records already in the research tree were re-read from the 65 evidence batches
(`enrichment/research/*-evidence-*.json`) and checked for batch-ID, profile-key and payload duplication.

| Check | Result |
| --- | --- |
| Evidence batches before Batch 066 | 65 |
| Duplicate batch IDs | 0 |
| Duplicate profile keys | 0 |
| Duplicate maintenance payloads (model + profile + category + source + locator) | 0 |
| Maintenance records before Batch 066 | 923 |
| Maintenance records after Batch 066 | 941 |
| Records carrying `status: PENDING_REVIEW` and `production_eligible: false` | 941 of 941 |

The 923 baseline records were heavily concentrated in tyre data, with little powertrain coverage:

| Category | Before 066 | After 066 |
| --- | --- | --- |
| `TYRE_WHEEL_APPROVAL` | 403 | 403 |
| `TYRE_SIZE_REFERENCE` | 330 | 331 |
| `ENGINE_OIL_REFILL_REFERENCE` | 147 | 149 |
| `COOLANT_CAPACITY_REFERENCE` | 17 | 20 |
| `ENGINE_OIL_CAPACITY_REFERENCE` | 9 | 9 |
| `AUTOMATIC_TRANSMISSION_CAPACITY_REFERENCE` | 7 | 9 |
| `CVT_FLUID_REFERENCE` | 4 | 5 |
| `MANUAL_TRANSMISSION_CAPACITY_REFERENCE` | 4 | 4 |
| `DIFFERENTIAL_FLUID_CAPACITY_REFERENCE` | 0 | 2 |
| `TRANSFER_FLUID_CAPACITY_REFERENCE` | 0 | 2 |
| `BRAKE_FLUID_SPECIFICATION_REFERENCE` | 0 | 2 |
| `WASHER_FLUID_CAPACITY_REFERENCE` | 0 | 2 |
| `COOLING_SYSTEM_TOTAL_CAPACITY_REFERENCE` | 1 | 1 |
| `POWER_STEERING_FLUID_CAPACITY_REFERENCE` | 0 | 1 |
| `BATTERY_CAPACITY_REFERENCE` | 1 | 1 |

Conclusion of the reconciliation: the baseline is internally consistent and does not need repair,
but it is not yet usable as a service dataset because differential, transfer, brake-fluid and
washer categories were absent and only one model carried a cooling-system total.

## 2. The twelve DDS sample families

The twelve keys in `DDS-asset-workspace/config/vinmerge_vehicle_family_specs.php` collapse to nine
WinMerge model IDs. Coverage before and after this batch:

| DDS family key | WinMerge model ID | Records before 066 | Added by 066 | Categories after 066 |
| --- | --- | --- | --- | --- |
| `chassis:HONDA/GG7` | `HONDA_FIT_SHUTTLE` | 1 (shared with GG8/GP2) | 0 | engine oil |
| `chassis:HONDA/GG8` | `HONDA_FIT_SHUTTLE` | — | 0 | — |
| `chassis:HONDA/GP2` | `HONDA_FIT_SHUTTLE` | — | 0 | — |
| `chassis:HONDA/ZE2` | `HONDA_INSIGHT` | 2 | 0 | engine oil, tyre approval |
| `chassis:NISSAN/NT32` | `NISSAN_X_TRAIL` | 3 | **6** | brake fluid, coolant, CVT, rear differential, engine oil, transfer, tyre approval, washer |
| `chassis:TOYOTA/FJA300` | `TOYOTA_LAND_CRUISER` | 1 | **12** | ATF, brake fluid, coolant, differential, engine oil, power steering, transfer, tyre size, tyre approval, washer |
| `type:MERCEDESBENZ/203.046/W203/SEDAN` | `MERCEDES_BENZ_C_CLASS` | 1 (shared) | 0 | tyre approval |
| `type:MERCEDESBENZ/204.252/S204/ESTATE` | `MERCEDES_BENZ_C_CLASS` | — | 0 | — |
| `type:MERCEDESBENZ/166.075/W166/SUV` | `MERCEDES_BENZ_GLE` | 1 | 0 | tyre approval |
| `type:LANDROVER/L462/L462/5DOORSUV` | `LAND_ROVER_DISCOVERY` | 1 | 0 | tyre approval |
| `candidate:BMW/VL32/E84` | `BMW_X1` | 1 | 0 | tyre approval |
| `candidate:BMW/FE82/E70` | `BMW_X5` | 2 | 0 | cooling-system total, tyre approval |

Before Batch 066 six of the nine model IDs held nothing but a TAS tyre approval, so the DDS sample
could not display a single fluid value for Mercedes-Benz, Land Rover or BMW.

## 3. What Batch 066 adds

Two families are now evidence-backed end to end from free OEM Japanese owner manuals.

### Nissan X-Trail T32 / NT32 (6 records)

Source: `nissan-xtrail-t32-om-jp` — X-TRAIL (T32) Japanese owner manual, `交換油脂類` page, document
id `t32j130619`.

| Category | Value |
| --- | --- |
| CVT fluid | Genuine CVT Fluid NS-3, 7.9 L (all vehicles) |
| Rear differential | Genuine Differential Oil Hypoid Super GL-5 80W-90, 0.55 L (4WD) |
| Transfer | Genuine Differential Oil Hypoid Super GL-5 80W-90, 0.31 L (4WD) |
| Brake fluid | Genuine Brake Fluid No.2500 (DOT3), no capacity published |
| Coolant | Genuine Super Long Life Coolant, 8.6 L including 0.85 L reservoir MAX |
| Washer | Genuine Window Washer Fluid, 5.0 L |

Engine oil is deliberately **not** duplicated: batch 031 already holds
`TARGET-NISSAN_X_TRAIL-10-031` at 3.6 L / 3.8 L from an archived T32 service manual, and the owner
manual publishes exactly the same 3.6 / 3.8 figures. That agreement is recorded here as
corroboration rather than as a second record.

### Toyota Land Cruiser 300 (12 records)

Source: `toyota-landcruiser-2404-cv` — LAND CRUISER 2024-04 owner manual, `メンテナンスデータ`.

| Profile | Category | Value |
| --- | --- | --- |
| VJA300W petrol | Engine oil | SP 0W-20 (alt. SN 5W-30), 7.0 L / 7.3 L with filter |
| VJA300W petrol | Coolant | SLLC 12.4 L (no rear A/C) or 14.6 L (rear A/C), intercooler 3.8 L |
| VJA300W petrol | ATF | ATF WS, 11.4 L |
| FJA300W diesel | Engine oil | C5 0W-20 (alt. DL-1 0W-30 / 5W-30), 6.2 L / 6.6 L |
| FJA300W diesel | Coolant | SLLC 16.0 L, intercooler 4.0 L |
| FJA300W diesel | ATF | ATF WS, 12.5 L |
| chassis-wide | Differential | front 1.16 L open / 1.32 L diff lock; rear 5.45 L open / 5.18 L diff lock / 5.25 L LSD (LX fluid) |
| chassis-wide | Transfer | LF 75W, 1.79 L |
| chassis-wide | Power steering | Genuine Power Steering Fluid, 1.1 L |
| chassis-wide | Brake fluid | Genuine Brake Fluid 2500H-A, no capacity published |
| chassis-wide | Washer | 4.8 L |
| chassis-wide | Tyre | 265/65R18 114V on 18×7½J and 265/55R20 109V on 20×8J, 230 kPa front and rear, wheel nuts 131 N·m |

The differential, transfer, power-steering, brake-fluid, washer and tyre tables are published
chassis-wide without an engine split, so they are recorded once under the shared profile
`OEM-JP-TOYOTA_LAND_CRUISER-LC300-SHARED-066` instead of being duplicated per engine.

## 4. Unresolved gaps

Seven of the nine target model IDs still hold tyre-only evidence. Every attempt was with free,
unauthenticated sources; no paid API or subscription was activated.

### Honda GG7 / GG8 / GP2 / ZE2

- The Honda Japan owner-manual catalogue (`/ownersmanual/HondaMotor/auto/data/search.json`) was
  enumerated and the manuals were located: `30TF76000_web.pdf` (2011 Fit Shuttle), `30TM86031` /
  `30TM86102` / `30TM86202` / `30TM86300` (2009-02 to 2013-05 Insight), all between 18 MB and 48 MB.
- All four PDFs use CID-keyed fonts with no usable `ToUnicode` mapping. Both pypdf and PyMuPDF
  return replacement characters for every Japanese glyph; only ASCII fragments such as
  `Fit Shuttle` and `00X30-TF7-6000` survive. The fluid tables are therefore unreadable without
  OCR of rendered pages, so no value was transcribed — transcribing from a garbled stream would
  have been fabrication.
- The HTML "WebOM" edition exists only for 2019-and-later models. `WebOMFolderName` is empty for
  `fitshuttle`, `fitshuttlehybrid`, `shuttle` and `insight`, and `/ownersmanual/webom/jpn/insight/2010/`
  returns 404.
- The US portal (`owners.honda.com`) is a Salesforce Aura single-page app with no static PDF link
  in the served markup, and it would have been US-market scoped in any case.

### Mercedes-Benz W203 / S204 / W166

- `mercedes-benz.de` and `mercedes-benz.co.jp` manual finders return HTTP 403.
- `mbusa.com/en/owners/manuals` returns HTTP 200 but is a OneWeb/Salesforce shell with no
  server-rendered document links.
- The official Operating Fluids portal (`operatingfluids.mercedes-benz.com`) is an SPA that
  publishes approved-fluid sheets per specification number; it carries no per-engine capacity
  table and exposes no static endpoint that could be cited as a capacity source.

### Land Rover L462

- `landrover.com/owners/...` paths all return 404; `ownerinfo.landrover.com` is the live iGuide.
- iGuide is VIN-gated. The document-lookup endpoint named in its own JavaScript,
  `/model/{lineCode}/years/{year}/index`, returned HTTP 500 for `L462`, `L319` and `L550`, and the
  model picker in the served HTML is now empty, so no document href could be resolved.

### BMW E84 / E70

- `bmw.co.jp`, `bmw.com` and `bmw.de` manual-entry pages all returned HTTP 000 (connection refused
  or blocked), and generic search engines returned no accessible BMW-owned manual document.

## 5. DDS readiness

- Each new record is scoped by `model_id`, `profile_key`, `market`, `frame_codes` and `engine`, and
  cites a single `source_id` with a table-level `source_locator`, so a DDS reviewer can re-read the
  exact OEM row.
- The two `candidate:` BMW keys and the four `type:` Mercedes keys remain candidate/type-level
  identities; nothing in this batch is attached to a BMW or Mercedes record, so that constraint is
  untouched.
- All 18 records are `status: PENDING_REVIEW` with `production_eligible: false`, and the batch is
  `production_eligible: false`. DDS must keep them out of the production lookup until the evidence
  review gate in `CUSTOMER-VEHICLE-PROFILE.md` is passed.
- Capacities are owner-manual reference quantities (規定量 / 参考値), not drain-and-refill or
  dry-fill values. The record `notes` fields say so explicitly.

## 6. Validation

```
python scripts/validate_research_coverage.py --write
python scripts/validate_research_coverage.py
```

Both pass. Post-batch index state:

| Metric | Value |
| --- | --- |
| Total models | 825 |
| Maintenance evidence records | 941 |
| Models with maintenance evidence | 825 |
| Fitment evidence records | 987 |
| Image candidates | 815 |
| Release-approved models | 0 |

## 7. Recommended next actions

1. Resolve the Honda gap with an OCR pass (render the fluid-table pages of `30TF76000_web.pdf`,
   `30TM86031` and `30TM86202`, OCR Japanese, then transcribe with page-level locators) — these are
   the four remaining chassis keys of the DDS sample.
2. Obtain the Mercedes-Benz, BMW and Land Rover owner manuals through a channel that is not
   bot-blocked or VIN-gated: EU RMI free-access registration, a dealer-provided handbook, or a
   licensed service-data subscription. Do not substitute third-party aggregator figures.
3. Extend the same owner-manual extraction to the remaining priority-1 families so that
   differential, transfer, brake-fluid and washer categories stop being chassis-specific one-offs.
