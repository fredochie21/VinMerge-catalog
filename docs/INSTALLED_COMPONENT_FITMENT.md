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
