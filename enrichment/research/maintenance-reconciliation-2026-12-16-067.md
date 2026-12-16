# Honda maintenance evidence reconciliation and Batch 067

- Date: 2026-12-16
- Branch: `opencode/evidence-enrichment-batch-065`
- Base commit: `70a80ac` (`feat(research): add Batch 066 OEM fluid references for two DDS sample families`)
- New batch: `enrichment/research/master-evidence-2026-12-16-067.json`
- Scope: review-only research. No frozen master, production index, DDS repository or deployment was modified.

## 1. What was reconciled

The Honda owner manuals that Batch 066 recorded as CID-keyed and unusable were re-opened with
PyMuPDF 1.28.2. The same official Japanese PDFs return a complete text layer, including the
`仕様` (specifications) pages, so the Batch 066 Honda gap statement is superseded. No OCR was used
for this batch.

| Check | Result |
| --- | --- |
| Evidence batches before Batch 067 | 66 |
| Duplicate batch IDs | 0 |
| Duplicate profile keys | 0 |
| Duplicate maintenance payloads (model + profile + category + source + locator) | 0 |
| Maintenance records before Batch 067 | 941 |
| Maintenance records after Batch 067 | 968 |
| Records carrying `status: PENDING_REVIEW` and `production_eligible: false` | 968 of 968 |

Batch 067 adds 27 Honda records: 16 for `HONDA_FIT_SHUTTLE` and 11 for `HONDA_INSIGHT`.
After the batch the two models carry 17 and 13 maintenance records respectively, including the
pre-existing engine-oil and tyre-approval records.

## 2. The four DDS Honda chassis keys

| DDS family key | WinMerge model ID | Profiles added | Records added | Categories after Batch 067 |
| --- | --- | --- | --- | --- |
| `chassis:HONDA/GG7` | `HONDA_FIT_SHUTTLE` | shared petrol, GG7 | 4 shared + 2 GG7 | engine oil, brake fluid, washer, tyre, CVT, coolant |
| `chassis:HONDA/GG8` | `HONDA_FIT_SHUTTLE` | shared petrol, GG8 | 4 shared + 3 GG8 | engine oil, brake fluid, washer, tyre, ATF, rear differential, coolant |
| `chassis:HONDA/GP2` | `HONDA_FIT_SHUTTLE` | GP2 | 7 | CVT, brake fluid, washer, tyre, coolant, hybrid high-voltage safety, IMA battery condition |
| `chassis:HONDA/ZE2` | `HONDA_INSIGHT` | ZE2 2010, ZE2 2012 | 7 + 4 | CVT, coolant, brake fluid, washer, tyre, engine oil, hybrid high-voltage safety, IMA battery condition |

The petrol GG7/GG8 rows that the owner manual prints chassis-wide are held in one shared profile
rather than duplicated per drive type. The hybrid GP2 rows are held under GP2 because the hybrid
manual is a separate document for a separate chassis.

## 3. Engine, motor and transmission identity

Owner manuals publish displacement, not engine codes. The codes below are corroborated from the
matching Honda Japan factbook pages, cited as separate sources. They are not inferred from the
supplier catalogue.

| Chassis | Engine | Motor | Transmission | Factbook evidence |
| --- | --- | --- | --- | --- |
| `DBA-GG7` | L15A, 1,496 cm3 | — | Honda Multi Matic S CVT | FIT SHUTTLE 2011-06, `主要諸元`, PDF p.13 |
| `DBA-GG8` | L15A, 1,496 cm3 | — | Electronically controlled 5-speed automatic | FIT SHUTTLE 2011-06, `主要諸元`, PDF p.13 |
| `DAA-GP2` | LDA, 1,339 cm3 | MF6 | Honda Multi Matic S CVT | FIT SHUTTLE 2011-06, `主要諸元`, PDF p.13 |
| `DAA-ZE2` (1.3 L) | LDA, 1,339 cm3 | MF6 | Honda Multi Matic S CVT | HYBRID INSIGHT 2009-02, `主要諸元`, PDF p.18 |
| `DAA-ZE2` (1.5 L Exclusive) | 1,496 cm3, code not printed | not printed | HMMF CVT (owner manual) | 2012-11 owner manual only; no 1.5 L code in the 2009-02 factbook |

The 1.5 L Insight Exclusive engine code is deliberately left unresolved. Neither the 2012-11
owner manual nor the 2009-02 factbook prints it, and assigning an L-series code from displacement
would be an inference, not evidence.

## 4. What Batch 067 adds

### Fit Shuttle petrol, shared rows (GG7 + GG8)

Source: `honda-fitshuttle-2011-om-jp` — フィット シャトル 2011-06 owner manual, document id
`30TF76000`.

| Category | Value |
| --- | --- |
| Engine oil | Ultra LEO SM 0W-20 (API SM/GF4), alternative Ultra LTD SM 5W-30; 3.4 L at oil change, 3.6 L with filter |
| Brake fluid | Honda Genuine Ultra Brake Fluid DOT3/DOT4; no capacity published |
| Washer | 2.0 L tank |
| Tyre | 185/60R15 84H at 230/210 kPa on 15×5½J; 185/55R16 83V at 220/210 kPa on 16×6J |

The tyre table is on printed p.265 / PDF p.267; the fluid table is on printed p.264 / PDF p.266.

### Fit Shuttle GG7 (2WD petrol)

| Category | Value |
| --- | --- |
| CVT fluid | Honda Genuine Ultra HMMF, 3.0 L at fluid change |
| Coolant | Honda Genuine Ultra e-Coolant, 50%; 4.56 L including 0.44 L reserve tank |

### Fit Shuttle GG8 (4WD petrol)

| Category | Value |
| --- | --- |
| ATF | Honda Genuine Ultra ATF DW-1, 2.2 L at fluid change |
| Rear differential | Honda Genuine Ultra DPSF-II, 1.0 L at fluid change, 4WD only |
| Coolant | Honda Genuine Ultra e-Coolant, 50%; 4.53 L including 0.44 L reserve tank |

### Fit Shuttle GP2 (hybrid)

Source: `honda-fitshuttlehybrid-2011-om-jp` — フィット シャトル ハイブリッド 2011-06 owner
manual, document id `30TF96002`.

| Category | Value |
| --- | --- |
| CVT fluid | Honda Genuine Ultra HMMF, 2.8 L at fluid change |
| Brake fluid | Honda Genuine Ultra Brake Fluid DOT3/DOT4; no capacity published |
| Washer | 2.0 L tank |
| Tyre | 185/60R15 84H at 230/210 kPa on 15×5½J; the hybrid manual lists no 16-inch option |
| Coolant | Honda Genuine Ultra e-Coolant, 50%; 4.56 L including 0.44 L reserve tank |
| High-voltage safety | IMA system uses 100 V; do not touch orange high-voltage parts or wiring; inspection/repair at a Honda dealer; Ni-MH battery |
| IMA battery condition | Keep the cooling-air intake clear; drive at least 30 minutes once a month to charge; inspect if the IMA/charge warning lamp illuminates |

### Insight ZE2 2010-02 edition

Source: `honda-insight-2010-om-jp` — インサイト 2010-02 owner manual, document id `30TM86031`.

| Category | Value |
| --- | --- |
| CVT fluid | Honda Genuine Ultra HMMF, 2.8 L at fluid change |
| Coolant | Honda Genuine Ultra e-Coolant, 50%; 4.55 L including 0.44 L reserve tank |
| Brake fluid | Honda Genuine Brake Fluid DOT3/DOT4; no capacity published |
| Washer | 2.5 L tank |
| Tyre | 175/65R15 84S at 230/230 kPa on 15×5½J for G/L; 185/55R16 83V at 230/220 kPa on 16×6J for LS |
| High-voltage safety | IMA system uses 100 V; do not touch orange high-voltage parts or wiring; inspection/repair at a Honda dealer; Ni-MH battery |
| IMA battery condition | Keep the cooling-air intake clear; drive at least 30 minutes once a month to charge; inspect if the IMA/charge warning lamp illuminates |

### Insight ZE2 2012-11 edition

Source: `honda-insight-2012-om-jp` — インサイト 2012-11 owner manual, document id `30TM86202`.

| Category | Value |
| --- | --- |
| Engine oil, 1.3 L | Ultra Green 0W-20 as the most fuel-efficient grade, alternative Ultra LEO SN (API SN) 0W-20; 3.0 L at oil change, 3.2 L with filter |
| Engine oil, 1.5 L Exclusive | Ultra Green 0W-20 as the most fuel-efficient grade, alternative Ultra LEO SN (API SN) 0W-20; 3.4 L at oil change, 3.6 L with filter |
| Coolant | 4.41 L for the 1.3 L, 4.35 L for the 1.5 L, both including 0.44 L reserve tank |
| Tyre | 185/60R15 84H at 230/220 kPa on 15×6J; 185/55R16 83V at 230/220 kPa on 16×6J |

The 2012-11 edition publishes 2.8 L HMMF, DOT3/DOT4 brake fluid and a 2.5 L washer tank. Those
figures match the 2010-02 records and are not repeated as separate maintenance payloads. The 1.3 L
engine-oil figures match the existing supplier record, but that record stops at 2011-11, so the
2012-11 1.3 L row is recorded here to cover the later edition.

## 5. Deliberate omissions

- **GP2 engine oil.** The hybrid manual publishes 3.0 L / 3.2 L, which duplicates the existing
  supplier record `CAP-OIL-HONDA_FIT_SHUTTLE-028`. It is retained as OEM corroboration in this
  report, not as a second record.
- **Insight 2010-02 1.3 L engine oil.** The 2010-02 manual publishes 3.0 L / 3.2 L, which
  duplicates `CAP-OIL-HONDA_INSIGHT-028` for its 2009-02 to 2011-11 range. Not re-recorded.
- **2012-11 HMMF, brake fluid and washer.** These are unchanged from the 2010-02 edition and are
  already recorded under `OEM-JP-HONDA_INSIGHT-ZE2-067`. The 2012-11 profile records the changed
  coolant and tyre data plus both engine-oil rows for the later edition.
- **Service intervals.** The owner manuals state that replacement intervals are in the separate
  `メンテナンスノート`, which was not available in this pass. No interval was inferred from
  mileage, calendar time or the presence of a maintenance reminder.
- **Failure diagnostics.** The batch records warning-lamp references where they are part of a
  hybrid requirement, but does not claim a diagnostic procedure or a failure-symptom matrix.

## 6. Remaining gaps

- Mercedes-Benz W203/S204/W166, Land Rover L462 and BMW E84/E70 remain tyre-only or nearly empty.
  The Batch 066 access findings still apply: HTTP 403, VIN-gated iGuide, or unreachable BMW manual
  portals.
- The 2012-11 Insight 1.5 L engine code is unresolved.
- Honda service intervals, fluid-change intervals and the full maintenance notebook are not in this
  batch.
- The later Honda manual editions `30TF96201` (2013-06) and `30TM86300` (2014-05) were not read;
  all values are scoped to the editions cited above.
- No part numbers, filter numbers or fitment interchange claims were added.

## 7. DDS readiness

- Every record is scoped by `model_id`, `profile_key`, `market`, `frame_codes` and `engine`, and
  cites a single `source_id` with a table- or page-level `source_locator`.
- The four DDS Honda chassis keys now carry fluid, tyre and hybrid-system evidence rather than a
  single engine-oil row.
- All 27 new records are `status: PENDING_REVIEW` with `production_eligible: false`; the batch is
  `production_eligible: false`.
- Capacities are owner-manual `交換時` reference quantities, not dry-fill or flush quantities. The
  record notes state this explicitly.
- DDS must keep the records out of the production lookup until the evidence review gate in
  `CUSTOMER-VEHICLE-PROFILE.md` is passed.

## 8. Validation

```
python scripts/validate_research_coverage.py --write
python scripts/validate_research_coverage.py
```

Both pass. Post-batch index state:

| Metric | Value |
| --- | --- |
| Total models | 825 |
| Maintenance evidence records | 968 |
| Models with maintenance evidence | 825 |
| Fitment evidence records | 987 |
| Image candidates | 815 |
| Release-approved models | 0 |

## 9. Recommended next actions

1. Obtain the Honda `メンテナンスノート` for GG7/GG8/GP2/ZE2 so engine-oil, CVT/ATF, coolant and
   brake-fluid change intervals can be recorded with OEM locators.
2. Resolve the 2012-11 Insight 1.5 L engine code from a Honda factbook, press release or parts
   catalogue; do not assign an L-series code from displacement.
3. Continue the remaining DDS families (Mercedes-Benz W203/S204/W166, Land Rover L462, BMW
   E84/E70) through a non-blocked or licensed channel, and record unresolved gaps rather than
   substituting third-party aggregator values.
4. Review Batch 067 against the DDS maintenance contract and, only after approval, map the scoped
   records into the production lookup.
