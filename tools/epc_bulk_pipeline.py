#!/usr/bin/env python3
"""Deterministic, review-only EPC record reconciliation for VinMerge.

Reads JSON/JSONL research snapshots from one or more roots. Never mutates inputs,
never invents fitment, and never writes to the production master. Python stdlib only.
"""
from __future__ import annotations
import argparse, hashlib, json, os, sys
from collections import defaultdict
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
PART_KEYS = ("part_number", "oem_part_number", "manufacturer_part_number", "mpn", "sku", "part_no")
ID_KEYS = ("record_id", "id", "component_id", "product_id", "profile_key")
VIN_KEYS = ("vin", "chassis_number", "chassis", "frame_number", "frame_code", "frame_prefix", "sample_identifier")
SYSTEM_KEYS = ("component_system", "assembly_group", "system", "category", "component_category", "assembly")
EVIDENCE_KEYS = ("evidence", "sources", "source_refs", "references")
IMAGE_KEYS = ("image", "images", "image_url", "photo", "product_image")
DIAGRAM_KEYS = ("diagram", "diagrams", "exploded_view", "assembly_diagram", "diagram_url")
REVIEW_ONLY = {"PENDING_REVIEW", "pending_review", "DRAFT", "draft", "GAP", "gap", "CONDITIONAL", "conditional"}

def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))

def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()

def walk(value: Any, source: str, path: str = "$"):
    if isinstance(value, dict):
        yield value, source, path
        for k, v in value.items():
            if isinstance(v, (dict, list)):
                yield from walk(v, source, f"{path}.{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            if isinstance(v, (dict, list)):
                yield from walk(v, source, f"{path}[{i}]")

def first(obj: dict, keys):
    for key in keys:
        v = obj.get(key)
        if v not in (None, "", [], {}):
            return v
    return None

def flatten_evidence(value):
    if value is None: return []
    return value if isinstance(value, list) else [value]

def record_candidate(obj: dict) -> bool:
    return bool(first(obj, ID_KEYS) or first(obj, PART_KEYS)) and (
        first(obj, PART_KEYS) is not None or first(obj, SYSTEM_KEYS) is not None
    )

def record_key(obj: dict) -> str:
    # Identity is never rewritten. Prefer stable source record ID; otherwise a
    # conservative composite including configuration scope and part identity.
    rid = first(obj, ID_KEYS)
    if rid: return "id:" + str(rid)
    part = first(obj, PART_KEYS)
    model = first(obj, ("canonical_model_id", "model_id", "vehicle_profile_id"))
    scope = first(obj, ("configuration_scope", "configuration_id", "frame_code", "frame_prefix"))
    maker = first(obj, ("manufacturer", "brand"))
    return "composite:" + digest([maker, part, model, scope])

def serializable_input(path: Path):
    try:
        if path.suffix.lower() == ".jsonl":
            with path.open(encoding="utf-8") as f:
                for n, line in enumerate(f, 1):
                    if line.strip():
                        yield json.loads(line), f"{path}:{n}"
        elif path.suffix.lower() == ".json":
            with path.open(encoding="utf-8") as f:
                yield json.load(f), str(path)
    except (OSError, UnicodeError, json.JSONDecodeError) as e:
        raise ValueError(f"INPUT_ERROR {path}: {e}") from e

def load_records(roots):
    records, rejected, inputs = {}, [], []
    for root in roots:
        p = Path(root)
        files = [p] if p.is_file() else sorted(p.rglob("*.json")) + sorted(p.rglob("*.jsonl"))
        for file in files:
            if not file.is_file(): continue
            inputs.append(str(file))
            for data, source in serializable_input(file):
                for obj, origin, locator in walk(data, source):
                    if not record_candidate(obj): continue
                    key = record_key(obj)
                    entry = records.setdefault(key, {"record": obj, "sources": [], "locators": [], "evidence": []})
                    # Conflicting payloads are not silently overwritten. Preserve variants.
                    if canonical(entry["record"]) != canonical(obj):
                        entry.setdefault("variants", []).append(obj)
                    entry["sources"].append(origin)
                    entry["locators"].append(locator)
                    for ek in EVIDENCE_KEYS:
                        entry["evidence"].extend(flatten_evidence(obj.get(ek)))
    return records, rejected, sorted(set(inputs))

def classify_scope(obj):
    text = " ".join(str(obj.get(k, "")) for k in ("verification_level","scope_level","fitment_scope","verification_status","applicability_level")).lower()
    if obj.get("exact_vin_verified") is True or "exact_vin" in text or "vin_verified" in text:
        return "EXACT_VIN_VERIFIED"
    if obj.get("configuration_verified") is True or "configuration" in text or "model_level" in text:
        return "CONFIGURATION_LEVEL_CANDIDATE"
    return "UNRESOLVED_SCOPE"

def status_of(obj):
    return str(first(obj, ("review_status","publication_status","status","approval_status")) or "UNSPECIFIED")

def assets_present(obj, keys):
    for k in keys:
        v = obj.get(k)
        if v not in (None, "", [], {}): return True
    return False

def build_report(records, rejected, inputs):
    by_vehicle, by_system = defaultdict(lambda: {"records":0,"exact_vin_verified":0,"configuration_candidates":0,"unresolved":0}), defaultdict(int)
    gaps = {"exact_sku_images": [], "exploded_diagrams": []}
    output, validation = [], []
    for key, entry in sorted(records.items()):
        obj = entry["record"]
        vehicle = str(first(obj, VIN_KEYS) or first(obj, ("canonical_model_id","model_id")) or "UNMAPPED")
        system = str(first(obj, SYSTEM_KEYS) or "UNCLASSIFIED")
        scope = classify_scope(obj)
        by_vehicle[vehicle]["records"] += 1
        by_vehicle[vehicle][{"EXACT_VIN_VERIFIED":"exact_vin_verified","CONFIGURATION_LEVEL_CANDIDATE":"configuration_candidates","UNRESOLVED_SCOPE":"unresolved"}[scope]] += 1
        by_system[system] += 1
        part = first(obj, PART_KEYS)
        if part and not assets_present(obj, IMAGE_KEYS):
            gaps["exact_sku_images"].append({"record_key":key,"part_number":part,"vehicle":vehicle,"system":system})
        if not assets_present(obj, DIAGRAM_KEYS):
            gaps["exploded_diagrams"].append({"record_key":key,"vehicle":vehicle,"system":system})
        evidence = entry["evidence"]
        # Preserve all source fields; append only pipeline metadata in wrapper.
        output.append({"record_key":key,"record":obj,"source_files":sorted(set(entry["sources"])),"source_locators":sorted(set(entry["locators"])),"evidence_union":dedupe(evidence),"scope_classification":scope,"review_status":status_of(obj),"production_eligible":False})
        if not first(obj, ID_KEYS): validation.append({"record_key":key,"issue":"MISSING_STABLE_RECORD_ID","severity":"warning"})
        if not evidence: validation.append({"record_key":key,"issue":"NO_EVIDENCE_ARRAY","severity":"warning"})
        if status_of(obj).lower() in ("verified","approved") and not evidence:
            validation.append({"record_key":key,"issue":"APPROVAL_WITHOUT_EVIDENCE","severity":"error"})
    return {
      "pipeline_version":VERSION,"input_files":inputs,
      "counts":{"unique_records":len(records),"duplicate_occurrences":sum(max(0,len(x["sources"])-1) for x in records.values()),"rejected_records":len(rejected),"validation_errors":sum(x["severity"]=="error" for x in validation)},
      "records":output,"coverage":{"by_vehicle":dict(sorted(by_vehicle.items())),"by_component_system":dict(sorted(by_system.items()))},
      "asset_gaps":gaps,"rejected":rejected,"validation":validation,
      "safety":{"production_eligible_records":0,"production_write_performed":False,"fitment_inference_performed":False,"paid_inference_used":False}
    }

def dedupe(items):
    found = {}
    for item in items:
        found[canonical(item)] = item
    return [found[k] for k in sorted(found)]

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--input",action="append",required=True,help="JSON/JSONL file or directory; repeat for synchronized branch exports")
    ap.add_argument("--out",required=True,help="Output directory (never the production catalogue)")
    ap.add_argument("--checkpoint-every",type=int,default=250,help="Records per deterministic checkpoint")
    args=ap.parse_args(argv)
    if args.checkpoint_every < 1: ap.error("--checkpoint-every must be >= 1")
    out=Path(args.out); out.mkdir(parents=True,exist_ok=True)
    records,rejected,inputs=load_records(args.input)
    report=build_report(records,rejected,inputs)
    # Stable chunk files make interrupted/repeated runs resumable and idempotent.
    rows=report["records"]
    for start in range(0,len(rows),args.checkpoint_every):
        chunk=rows[start:start+args.checkpoint_every]
        name=f"checkpoint-{start//args.checkpoint_every+1:05d}.json"
        (out/name).write_text(json.dumps({"start":start,"end":start+len(chunk),"records":chunk},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"reconciled-review-only.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    summary={k:v for k,v in report.items() if k!="records"}
    (out/"validation-report.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report["counts"],sort_keys=True))
    return 1 if report["counts"]["validation_errors"] else 0

if __name__=="__main__":
    raise SystemExit(main())
