"""Deterministic structural/provenance/identity checks for this research-only pilot.
A pass never independently proves specifications or authorizes a ledger import.
Run with the authoritative, pinned task JSON and gap ledger as arguments.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
import jsonschema

HERE = Path(__file__).resolve().parent
def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def normalize(s):
    return " ".join(s.casefold().split())

def validate(payload, manifest, task, ledger, raw, schema, expected_reservation):
    errors = [f"schema: {e.message}" for e in jsonschema.Draft7Validator(schema).iter_errors(payload)]
    if errors:
        return errors
    if manifest.get("payload_sha256") != hashlib.sha256(raw).hexdigest():
        errors.append("payload digest mismatch")
    if payload["task_id"] != task.get("task_id") or manifest.get("task_id") != task.get("task_id"):
        errors.append("task ID mismatch")
    if payload["reservation_commit"] != manifest.get("reservation_commit") or payload["reservation_commit"] != expected_reservation:
        errors.append("reservation pointer mismatch")
    if set(payload["model_ids"]) != set(task.get("model_ids", [])) or payload["slices"] != task.get("slices"):
        errors.append("scope mismatch")
    canonical = {r["canonical_model_id"]: set(r["slices"]) for r in ledger["records"]}
    if len(canonical) != 825 or any(not set(payload["slices"]) <= canonical.get(m, set()) for m in payload["model_ids"]):
        errors.append("canonical membership/slice mismatch")
    seen_ids, seen_keys, observed_models, grade_keys = set(), set(), set(), set()
    for p in payload["profiles"]:
        c = p["configuration"]
        mid, source = p["canonical_model_id"], payload["sources"].get(p["source_id"])
        observed_models.add(mid)
        if mid not in payload["model_ids"] or p["slice"] not in payload["slices"]:
            errors.append("out-of-scope profile")
        if not source or source["market"] != p["market"]:
            errors.append("missing/inapplicable provenance")
        if p["profile_id"] in seen_ids:
            errors.append("duplicate profile ID")
        seen_ids.add(p["profile_id"])
        # Identical configuration identity across different IDs is a replay,
        # including whitespace/case variants. Conflicting overlapping grade
        # assignments require adjudication, not last-write-wins.
        key = tuple(normalize(str(v)) for v in (mid,p["market"],c["model_type_code"],c["engine_code"],c["drivetrain"],c["transmission_technology"],c["transmission_description"]))
        if key in seen_keys:
            errors.append("semantic duplicate configuration identity")
        seen_keys.add(key)
        for grade in p["grade_scope"]:
            # CR-Z CVT and MT may legitimately share a grade.
            g = tuple(normalize(str(v)) for v in (mid,p["market"],c["model_type_code"],c["transmission_technology"],grade))
            if g in grade_keys:
                errors.append("overlapping grade configuration")
            grade_keys.add(g)
    if observed_models != set(payload["model_ids"]):
        errors.append("missing model checkpoint")
    if sorted(r["canonical_model_id"] for r in payload["jdm_reconciliation"]) != sorted(payload["model_ids"]):
        errors.append("incomplete JDM prior-reference reconciliation")
    counts = {"models":len(observed_models), "profiles":len(seen_ids), "field_values":sum(len(p["configuration"]) for p in payload["profiles"]), "sources":len(payload["sources"])}
    if manifest.get("counts") != counts:
        errors.append("manifest counts mismatch")
    if manifest.get("production_eligible") is not False or manifest.get("authoritative_completion_credit") != 0:
        errors.append("manifest attempts promotion")
    return errors

def main():
    task, ledger = map(load,sys.argv[1:3])
    expected_reservation = sys.argv[3]
    raw = (HERE/"configurations.json").read_bytes()
    errors = validate(json.loads(raw),load(HERE/"manifest.json"),task,ledger,raw,load(HERE/"checkpoint_schema.json"),expected_reservation)
    if errors:
        print("\n".join(errors)); return 1
    print("CHECKPOINT PASS: scope, schema, membership, provenance structure, semantic dedup, digest, counts and publication gates")
    return 0

if __name__ == "__main__":
    sys.exit(main())
