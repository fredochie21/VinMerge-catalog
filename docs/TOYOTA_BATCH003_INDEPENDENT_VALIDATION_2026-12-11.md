# Toyota Batch 003 — independent configuration validation

**Review date:** 2026-12-11  
**Branch:** `research/audit-continuation-2026-12-11`  
**Canonical baseline:** 825-model gap ledger at `main` commit `978db851999e289414340107c7391fdaff506925`  
**Scope:** Toyota Hilux, Land Cruiser, Land Cruiser Prado, Hiace and RAV4 profiles already present in Batch 003.

## Outcome

This is a source audit of existing profiles, not a new catalogue build. Existing records remain evidence-only, pending review, non-production-eligible, and contain zero parts-fitment records. The canonical 825-model catalogue and main branch were not changed.

| Family | Independent check | Result / limitation |
|---|---|---|
| Hilux LN147 | Toyota 1997 lineage; 1998 Japan PartSouq EPC entry; Eiken VIC filter catalogue | **Source conflict recorded.** PartSouq identifies LN147-PRMDS as 3000CC diesel, Double Cab, manual, 1997-08 to 2004-07. Eiken separately identifies LN147 2WD pickup, 5L diesel, 3000 cc, 1997.8–2004.7. Toyota's official lineage table explicitly places 1RZ-E/1,998 cc in the LN147 representative-grade column. Retain the corrected 5L assignment with the conflict visible and human review required; do not call the Toyota table a proven row misalignment. |
| Hilux AN120/AN130 export | Toyota 2015 GD-engine release and Toyota 2016 Europe service-manual model-code table | 1GD-FTV = 2,754 cc and 2GD-FTV = 2,393 cc confirmed by Toyota. Model-code, drivetrain, cab and destination distinctions remain source-specific; do not generalize to every Hilux. |
| Land Cruiser 300 | Toyota 2021 Japan launch release | Japan launch source confirms V35A-FTS 3.5-litre petrol and F33A-FTV 3.3-litre diesel, each with Direct Shift-10AT. Market-specific codes/packages are not inferred. |
| Land Cruiser 70 / 100 | Existing Toyota history/service-manual source set | Retain as separate series/family profiles. The 70-series engine families and 100-series IFS/rigid-axle distinctions are not collapsed. Export destination details remain pending independent review. |
| Prado 150 | Toyota 17 June 2015 Japan release; Toyota GD engine release | Japan release confirms 1GD-FTV 2,754 cc diesel, 2TR-FE 2,693 cc petrol, full-time 4WD and 6-speed automatic for listed Japan grades. Do not assign 1GD-FTV before its 2015 introduction or generalize Japan grade/output data to all export destinations. |
| Hiace H200 | Toyota 23 August 2004 Japan launch release | Confirms 1TR-FE 1,998 cc petrol, 2TR-FE 2,693 cc petrol, 2KD-FTV 2,494 cc diesel and body/grade-specific 2WD/4WD and transmission combinations. Export 1KD-FTV branch remains unresolved by exact chassis/date and is not assigned to every KDH code. |
| Hiace H300 | Existing model-code manual source | GDH/1GD and GRH/7GR family-level decoding retained; complete body, transmission, steering, drive and destination suffixes still required before individual assignment. |
| RAV4 XA30/XA40/XA50 | Toyota XA30 lineage; Toyota EPC mirror and service-manual mirrors for later generations | XA30 Japan ACA31W/ACA36W and 2AZ-FE family is supported by Toyota lineage. XA40/XA50 market and engine mappings remain catalogue/service-manual evidence pending independent destination-specific corroboration; do not promote family mappings to VIN-level identities. |

## LN147 source reconciliation

The accepted corrected configuration remains:

- Chassis/model code: LN147 / LN147-PRMDS
- Engine: 5L diesel, 2,985 cc
- Drive: 2WD
- Body: Double Cab pickup
- Transmission: manual; gear count not asserted
- Production: 1997-08 to 2004-07

Evidence retained:
1. [PartSouq — 1998 Japan Toyota Hilux LN147-PRMDS EPC entry](https://partsouq.com/en/catalog/toyota/vehicle/JP/1998/HILUX/LN147-PRMDS/category/1/vin/LN1470002528): the vehicle details identify 3000CC diesel, Double Cab, manual transmission and the production interval.
2. [Eiken Industries — VIC Filter Catalogue, page 67](https://keyparts.jp/wp-content/uploads/2019/05/VIC_2019_CATALOG.pdf#page=67): the LN147 row identifies 2WD pickup, diesel 5L, 3000 cc, 1997.8–2004.7.
3. [Toyota official 75-year Hilux lineage page](https://www.toyota-global.com/company/history_of_toyota/75years/vehicle_lineage/car/id60015606/index.html): the representative-grade table shows LN147 alongside 1RZ-E/1,998 cc, in direct disagreement with the two application records above.

The conflict is now explicit in the LN147 profile. The correction is preserved, but it is not treated as uncontested or production-verified. Resolution requires a Toyota EPC record or other primary chassis-specific source that directly reconciles the official lineage table with the engine-specific application records.

## Other primary-source checks

- [Toyota 2015 GD diesel engine release](https://global.toyota/en/detail/8348091/): 1GD-FTV 2,754 cc and 2GD-FTV 2,393 cc.
- [Toyota Land Cruiser 300 launch release, 2 August 2021](https://global.toyota/en/newsroom/toyota/35758437.html): V35A-FTS, F33A-FTV and Direct Shift-10AT Japan launch grades.
- [Toyota Prado update, 17 June 2015](https://global.toyota/jp/newsroom/toyota/21805205.html): 1GD-FTV 2,754 cc, 2TR-FE 2,693 cc, full-time 4WD and 6 Super ECT for Japan grades.
- [Toyota Hiace H200 launch, 23 August 2004](https://global.toyota/jp/detail/1592447): engine, drive, transmission and body/grade combinations.
- [Toyota official 2012 vehicle lineup](https://www.toyota-global.com/company/history_of_toyota/75years/data/conditions/product_lineup/vehicles.html): Alphard, Vellfire, Noah, Voxy, Sienta, Probox, Succeed, Hiace and other Toyota model names are separately enumerated. This supports keeping model identities distinct; it is not a technical configuration source.

## Guardrails retained

- No canonical model IDs added, deleted or renamed.
- No source family treated as a universal market configuration.
- No inferred VIN/chassis decode, trim, steering position, destination, gear count or fitment.
- No maintenance, fluid, battery, tyre, wheel or imagery-rights claim promoted from this configuration audit.
- No profile promoted to verified or production eligible.
- The LN147 source disagreement remains visible for human adjudication.

## Next review actions

1. Obtain a primary Toyota EPC/build-sheet source that reconciles LN147 engine assignment; retain both sides of the conflict until then.
2. Independently corroborate destination-specific Hilux, Land Cruiser, Prado, Hiace and RAV4 model-code/engine/drivetrain/transmission tuples.
3. Continue the 372 unprofiled models already covered by batches, then the 188 unreserved models outside batches, without touching Gemini's 20 reserved IDs.
4. Continue the separate 14-slice research plan: VIN/chassis identifiers, maintenance, fluids, transmission specifications, batteries, tyres, wheels and imagery rights.
5. Keep vehicle identity separate from parts fitment throughout.

