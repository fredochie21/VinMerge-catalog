# Phase 8B — unresolved conflicts and acceptance gates

## BMW X5 E70 — WBAFE82080LJ52269

- The supplied VIN contains a type-code pattern consistent with FE82, but no BMW AIR/ISTA/ETK build sheet or factory data card was obtained.
- BMW E70 training material names the engine N62B48O1 and lists 4,799 cc, 261 kW, 460 Nm, GA6HP26TU.
- BMW Japan press material names N62B48B and lists 4,798 cc, 261 kW, 475 Nm.
- Treat the suffix/market nomenclature and torque discrepancy as source-specific until BMW's factory record clarifies the target build.
- The PR #23 shorthand N62N is too imprecise for a canonical engine-code assertion.
- FE82 is the right-hand-drive European type-code application; do not infer Kenya registration/import market from that alone.

## BMW X1 E84 — WBAVL32020VN78595

- VL32 archive references identify sDrive18i, RHD Europe, N46B20O2, 110 kW, 2008-09 to 2009-11.
- Existing PR #23 records include N46B20B; separate type-approval and aftermarket catalogue records use N46B20B on other E84 type variants/production windows.
- Preserve N46B20O2 and N46B20B as conflicting nomenclature/application references; do not overwrite either with an assumed synonym.
- Gearbox is not established: 6MT and 6AT exist at model level. No exact gearbox code is asserted.

## Subaru Forester SH5 — SH5-044812

- Chassis family SH5 alone does not distinguish 2.0X/XS naturally aspirated from 2.0XT turbo grade.
- Model-level branches include EJ20 naturally aspirated (1,994 cc, 109 kW, 191 Nm) and EJ205 turbo family (1,994 cc, 169 kW, 319 Nm).
- Both 5MT and 4AT applications exist. Transmission codes TZ1B8LBZAA and TY758VBZAA are documented examples, not universal SH5 codes.
- Manual and automatic configurations use different centre-differential/AWD implementations.
- Obtain Subaru applied-model code plate / EPC by frame number before assigning engine suffix, gearbox, grade, output or service fluids.

## Nissan Serena HFC26 — HFC26-220039

- Nissan's C26 grade specification documents S-HYBRID MR20DD, 1.997 L, 108 kW, 210 Nm and 1.8 kW/53.6 Nm motor assist for a 2WD grade.
- Nissan's battery FAQ distinguishes S-HYBRID from non-hybrid and different 4WD equipment. Do not label the system as a full hybrid traction drivetrain.
- RE0F10F appears in a different 2013 HFC26 used-vehicle listing only. It is not confirmed for HFC26-220039.
- Confirm chassis-specific Nissan EPC grade, transmission model and production month before component fitment or fluid selection.

## Nissan Dualis KNJ10 — KNJ10-200123

- Nissan's J10 spec table distinguishes KJ10 2WD from KNJ10 4WD.
- KNJ10 4WD model-level specification: MR20DE 1.997 L, 101 kW, 200 Nm, regular petrol, Xtronic CVT-M6.
- No manufacturer source in this phase establishes a precise CVT assembly code for KNJ10-200123. Do not populate RE0F10A/JF011E as confirmed.
- Exact grade, production date and EPC serial break remain open.

## Maintenance data

No oil viscosity/approval, coolant specification, ATF/CVT fluid specification, or fixed service interval is promoted in this batch. A fluid must be linked to the exact engine/gearbox and market manual; a generic internet maintenance schedule is not sufficient. BMW CBS intervals are vehicle/condition dependent and must not be replaced with a fabricated fixed interval.

## Generalization fixtures

- Subaru PartSouq VIN example `JF1SH5LS59G037080` resolves to Forester SH5 and an EPC page with production metadata; it is a separate public sample, not the target chassis.
- Honda PartSouq example `GP2-3002761` demonstrates a Honda frame lookup and DAA-GP2 Fit Shuttle Hybrid EPC context.
- Toyota PartSouq public examples `NMTBT3JE10R050011` (Corolla) and `JTMWRREV70D005679` (RAV4) are search-input examples only. They are not decoded here and must not be used to infer their model/grade.
- Nissan HFC26 public used-vehicle example chassis `122451` is distinct from target serial `220039`; its seller-reported RE0F10F must not be transferred to the target.

## Required next evidence

1. BMW AIR/ISTA vehicle order or ETK VIN lookup for both supplied VINs.
2. Subaru FAST/EPC lookup for SH5-044812, including applied-model/option code.
3. Nissan FAST/EPC lookup for HFC26-220039 and KNJ10-200123, including production month and transmission assembly.
4. OEM owner manuals or service schedules tied to each confirmed engine/gearbox/market.
5. Independent reviewer sign-off before any `verified` or `production_eligible` transition.
