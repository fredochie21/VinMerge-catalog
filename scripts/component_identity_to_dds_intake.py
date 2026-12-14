"""Map VinMerge component identity records to DDS PR #70 review intake.

Output is review-only (production_eligible is always False):
  pending_dds_records  payloads matching ReviewedComponentEvidence::submit rules (admin must review)
  research_cases       unresolved_fitment cases for the confirm-then-quote path
  gaps                 per-record blocking reasons
Records lacking an OEM assembly number, a trusted HTTPS source or an exact hybrid
state never become intake payloads.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.component_identity_resolver import CONFIRM_STEPS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SOURCE_TYPE_MAP = {"manufacturer": "manufacturer", "oem_catalogue": "manufacturer_parts_catalogue"}
HYBRID_MAP = {"none": "non_hybrid", "mild_s_hybrid": "hybrid", "full": "hybrid"}
HYBRID_ARCH = {"none": "none", "mild_s_hybrid": "mild hybrid (S-Hybrid ECO motor)", "full": "full hybrid"}
CATEGORIES = {"engine", "gearbox"}
INTERCHANGE_SCOPE = ("controller", "connectors", "mounts", "ratio")
UNKNOWN = (None, "", "unknown")


def _make_model(model_id):
    make, _, model = model_id.partition("_")
    return make.title(), model.replace("_", " ").title()


def _blockers(rec):
    ident, app = rec["identity"], rec["applicability"]
    code = ident["engine_code"] if rec["component_category"] == "engine" else ident["family_code"]
    b = []
    if rec["component_category"] not in CATEGORIES:
        b.append("category_not_supported_by_pr70")
    if rec["configuration_scope"] not in ("factory", "donor"):
        b.append("configuration_scope_not_intake_eligible")
    if rec["review_status"] != "pending_review":
        b.append("review_status_not_pending_review")
    if not ident["manufacturer"]:
        b.append("manufacturer")
    if not code:
        b.append("component_code")
    if not ident["oem_assembly_numbers"]:
        b.append("assembly_number")
    if rec["hybrid"] not in HYBRID_MAP:
        b.append("hybrid_binary_state")
    for k in ("market", "production_range", "drivetrain"):
        v = app.get(k)
        if v in UNKNOWN or (k == "production_range" and "unconfirmed" in str(v)):
            b.append("scope." + k)
    if not _trusted(rec):
        b.append("trusted_https_source")
    return b


def _trusted(rec):
    return [e for e in rec["evidence"]
            if e["source_type"] in SOURCE_TYPE_MAP and e["source_reference"].startswith("https://")]


def _payload(rec):
    ident, app, ext = rec["identity"], rec["applicability"], rec.get("intake_extension", {})
    code = ident["engine_code"] if rec["component_category"] == "engine" else ident["family_code"]
    scope = dict(market=app["market"], production_range=app["production_range"], drivetrain=app["drivetrain"],
                 hybrid_architecture=HYBRID_ARCH[rec["hybrid"]])
    for k in INTERCHANGE_SCOPE:
        if ext.get(k):
            scope[k] = ext[k]
    common = dict(manufacturer=ident["manufacturer"], component_category=rec["component_category"],
                  component_code=code, assembly_number=ident["oem_assembly_numbers"][0],
                  hybrid=HYBRID_MAP[rec["hybrid"]], canonical_model_id=rec["canonical_model_id"], scope=scope,
                  evidence=[dict(source_type=SOURCE_TYPE_MAP[e["source_type"]], source_reference=e["source_reference"],
                                 claim=e["claim"]) for e in _trusted(rec)])
    out = []
    m = ext.get("maintenance")
    if m and all(m.get(k) for k in ("fluid_specification", "capacity", "capacity_basis", "procedure_reference")):
        out.append(dict(common, kind="maintenance", **{k: m[k] for k in
                   ("fluid_specification", "capacity", "capacity_basis", "procedure_reference")}))
    r = ext.get("replacement")
    if (r and r.get("relationship") in ("direct_replacement", "conditional", "conversion_candidate", "incompatible")
            and all(r.get(k) for k in ("manufacturer", "code", "assembly_number"))
            and r.get("hybrid") in ("hybrid", "non_hybrid") and all(scope.get(k) for k in INTERCHANGE_SCOPE)
            and (r["relationship"] != "direct_replacement" or r["hybrid"] == common["hybrid"])):
        out.append(dict(common, kind="interchange", relationship=r["relationship"],
                        replacement_manufacturer=r["manufacturer"], replacement_code=r["code"],
                        replacement_assembly_number=r["assembly_number"], replacement_hybrid=r["hybrid"]))
    return out


def _case(rec, blockers, created_at):
    app, ident = rec["applicability"], rec["identity"]
    make, model = _make_model(rec["canonical_model_id"])
    return {
        "case_id": "RC-" + rec["record_id"],
        "status": "review_required",
        "created_at": created_at,
        "trigger": "unresolved_fitment",
        "request": {
            "make": make, "model": model, "engine": ident["engine_code"],
            "transmission": ident["family_code"] if rec["component_category"] == "gearbox" else None,
            "drivetrain": app["drivetrain"], "market": app["market"],
            "requested_part": rec["component_category"], "part_number": None,
            "confirmation_steps": CONFIRM_STEPS, "fitment_claim": "none",
            "identity_confidence": rec["confidence"],
        },
        "reason": "Exact compatibility not established; blocking: " + ", ".join(blockers),
        "candidate_relationships": [{"canonical_record_id": rec["record_id"], "relationship_type": "candidate_unverified"}],
    }


def build_intake(records, source_commit=None, created_at=None):
    created_at = created_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    pending, cases, gaps = [], [], []
    for rec in records:
        if rec.get("sourcing_action") == "do_not_offer" or rec["configuration_scope"] == "exclusion":
            gaps.append({"record_id": rec["record_id"], "blocking": ["excluded_configuration"]})
            continue
        blockers = _blockers(rec)
        payloads = [] if blockers else _payload(rec)
        if payloads:
            pending.extend(payloads)
            continue
        if not blockers:
            blockers = ["maintenance_or_interchange_data"]
        gaps.append({"record_id": rec["record_id"], "blocking": blockers})
        cases.append(_case(rec, blockers, created_at))
    return {"production_eligible": False, "review_required": True, "source_commit": source_commit,
            "pending_dds_records": pending, "research_cases": cases, "gaps": gaps}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--records", type=Path, nargs="+",
                   default=sorted((ROOT / "enrichment/component-identity").glob("*.records.json")))
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    recs = [r for f in a.records for r in json.loads(f.read_text(encoding="utf-8"))["records"]]
    sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip() or None
    report = build_intake(recs, sha)
    a.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{len(report['pending_dds_records'])} intake payloads; {len(report['research_cases'])} research cases; "
          f"{len(report['gaps'])} gaps; no automatic promotion")


if __name__ == "__main__":
    main()
