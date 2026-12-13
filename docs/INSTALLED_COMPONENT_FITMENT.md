# Installed-component research contract

Apply the schema to each scoped factory or donor configuration, not just each model name.
Do not infer current installed parts from the original VIN. A component label, supplier
listing or OCR observation is a candidate, never a direct interchange approval.
Never merge customer observations into the master catalogue.

Run `python scripts/component_fitment_gaps.py --out /tmp/component-gaps.json`
against the latest canonical ledger and reservation queue. This is a read-only overlay;
all 825 model IDs are covered by the research requirements, not by verified evidence.
For assigned models, route the new requirements to the existing owner of the relevant
slice, not a concurrent reservation. Check branch-specific reservations before claiming
new work. Use specs_configuration for engine/gearbox/hybrid identity, oem_parts_context
for assembly numbers, aliases_cross_reference for interchange, fluids_engine_trans
and maintenance_regional for installed component service data, and imagery_rights_cleared
for label/identification images. Submit reviewed claims on an isolated research branch.
Existing DDS bridge imports remain review-only; this contract does not authorize promotion.

Nissan Serena MR20: distinguish generations, hybrid architecture, exact gearbox code,
assembly identification, connectors, controller, drivetrain and OEM fluid procedure.
MR20 alone does not select a transmission; do not assert a specific Serena gearbox
code or interchange until credible configuration-specific evidence exists.

## Evidence handoff
Use `python scripts/component_evidence_handoff.py --out /tmp/dds-component-intake.json`.
The intake exporter validates canonical membership, exact component and assembly numbers,
manufacturer, hybrid state, scoped service procedure/capacity basis and trustworthy source types.
Each complete claim is emitted only as pending DDS admin intake; independent review is mandatory.
The all-model overlay now counts evidence records without treating them as verified coverage.
The Nissan C26 public manufacturer service-data lead is retained in research because the exact
installed component code and assembly are missing. It is explicitly not a fluid recommendation
for the founder's Serena. ZF service information 50145 EN (03.2023) likewise differentiates
transmission and pan variants; investigate an exact assembly before generating a DDS intake.
Source: https://aftermarket.zf.com/app/controller/ti/download/Binary/5a709c41-c80e-11ed-a2f4-00505690da53.pdf#page=2
