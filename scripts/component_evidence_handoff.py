"""Validate component evidence and emit *pending* DDS intake JSON, never promote.

Incomplete or label-only evidence is kept in research, not furnished as advice.
The DDS admin must independently review exact scope even if VinMerge was reviewed.
"""
import argparse
import json
from pathlib import Path

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema/vinmerge-installed-component.schema.json"
SCOPE_FIELDS = ["market", "production_range", "drivetrain", "hybrid_architecture"]
INTERCHANGE_FIELDS = ["controller", "connectors", "mounts", "ratio"]
TRUSTED = {"manufacturer", "manufacturer_parts_catalogue", "manufacturer_service_manual", "reviewed_technical_source"}


def handoff(records, model_ids):
    validator = jsonschema.Draft202012Validator(json.loads(SCHEMA.read_text()))
    pending, gaps = [], []
    for record in records:
        validator.validate(record)
        mid = record["canonical_model_id"]
        if mid not in model_ids:
            raise ValueError(f"Unknown canonical model: {mid}")
        category = record["component_category"]
        code = record.get("engine_code" if category == "engine" else "transmission_code")
        scope = record.get("constraints", {})
        sources = [e for e in record["evidence"] if e["source_type"] in TRUSTED
                   and e["source_reference"].startswith("https://")]
        requirements = (record["status"] in ("pending_review", "verified") and
                        record["configuration_scope"] in ("factory", "donor") and
                        category in ("engine", "gearbox") and code and record.get("manufacturer") and
                        record["assembly_number"] and record["hybrid"] in ("hybrid", "non_hybrid") and
                        all(scope.get(k) for k in SCOPE_FIELDS) and sources)
        if not requirements:
            gaps.append({"canonical_model_id": mid, "reason": "incomplete exact-assembly or source scope"})
            continue
        common = dict(canonical_model_id=mid, manufacturer=record["manufacturer"], component_category=category,
                      component_code=code, assembly_number=record["assembly_number"], hybrid=record["hybrid"],
                      scope={k: scope[k] for k in SCOPE_FIELDS + INTERCHANGE_FIELDS if scope.get(k)}, evidence=sources)
        before = len(pending)
        maintenance = record.get("maintenance", {})
        if all(maintenance.get(k) for k in ("fluid_specification", "capacity", "capacity_basis", "procedure_reference")):
            pending.append(dict(common, kind="maintenance", **maintenance))
        relationship = record["relationship"]
        if (relationship in ("direct_replacement", "conditional", "conversion_candidate", "incompatible") and
                all(record.get(k) for k in ("replacement_manufacturer", "replacement_component_code", "replacement_assembly_number")) and
                record.get("replacement_hybrid") in ("hybrid", "non_hybrid") and
                all(scope.get(k) for k in INTERCHANGE_FIELDS) and
                (relationship != "direct_replacement" or record["hybrid"] == record["replacement_hybrid"])):
            pending.append(dict(common, kind="interchange", relationship=relationship,
                                replacement_manufacturer=record["replacement_manufacturer"],
                                replacement_code=record["replacement_component_code"],
                                replacement_assembly_number=record["replacement_assembly_number"],
                                replacement_hybrid=record["replacement_hybrid"]))
        if len(pending) == before:
            gaps.append({"canonical_model_id": mid, "reason": "maintenance or interchange evidence incomplete"})
    return {"production_eligible": False, "review_required": True, "pending_dds_records": pending, "gaps": gaps}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--evidence-dir", type=Path, default=ROOT / "enrichment/installed-components")
    p.add_argument("--ledger", type=Path, default=ROOT / "orchestration/ledger/gap_ledger.json")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    ledger = json.loads(args.ledger.read_text())
    ids = {r["canonical_model_id"] for r in ledger["records"]}
    if len(ids) != 825:
        raise ValueError("Expected 825 canonical models")
    report = handoff([json.loads(p.read_text()) for p in sorted(args.evidence_dir.glob("*.json"))], ids)
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(f"{len(report['pending_dds_records'])} review intake records; {len(report['gaps'])} scoped gaps; no automatic promotion")


if __name__ == "__main__":
    main()
