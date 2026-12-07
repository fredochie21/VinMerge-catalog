#!/usr/bin/env python3
"""Produce a reproducible preflight gap inventory. Never promote research records."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "enrichment/research"

def read(p):
    return json.loads(p.read_text(encoding="utf-8"))

def image_key(url):
    p = urlsplit(url)
    return (p.netloc.lower(), unquote(p.path).replace("_", " ").strip())

def audit():
    index = read(RESEARCH / "coverage-index-825.json")
    models = {r["model_id"]: {"model_id": r["model_id"], "priority": r["priority"], "configurations": 0, "configurations_with_engine": 0, "fitment_rows": 0, "fitment_missing_both_part_numbers": 0, "fitment_no_engine": 0, "fitment_no_explicit_frame": 0, "maintenance_categories": {}, "image_rows": 0, "shared_image_pages": [], "production_eligible": False} for r in index["records"]}
    by_category = collections.Counter()
    source_urls = set()
    image_owners = collections.defaultdict(set)
    image_rows = collections.Counter()
    totals = collections.Counter()
    batch_hashes = {}
    for path in sorted(RESEARCH.glob("*-evidence-*.json")):
        b = read(path)
        batch_hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        sources = b["sources"]
        source_urls.update(s["url"] for s in sources.values() if s.get("url"))
        totals["source_entries"] += len(sources)
        profiles = {p.get("profile_key") or p.get("key"): p for p in b["profiles"]}
        for p in profiles.values():
            m = models[p["canonical_model_id_candidate"]]
            if p.get("scope_level", "DOCUMENTED_CONFIGURATION") == "DOCUMENTED_CONFIGURATION":
                m["configurations"] += 1
                m["configurations_with_engine"] += bool(p.get("engine"))
            totals["profiles"] += 1
        for field in ("fitments", "maintenance", "images"):
            for row in b.get(field, []):
                profile = profiles.get(row.get("profile_key"), {})
                mid = row.get("model_id") or profile["canonical_model_id_candidate"]
                m = models[mid]
                assert row.get("production_eligible") is False and row.get("status") == "PENDING_REVIEW"
                totals[field] += 1
                if field == "fitments":
                    m["fitment_rows"] += 1
                    m["fitment_missing_both_part_numbers"] += not (row.get("manufacturer_part_number") or row.get("oe_reference"))
                    m["fitment_no_engine"] += not bool(row.get("engine"))
                    m["fitment_no_explicit_frame"] += not bool(row.get("frame_codes") or profile.get("frame_prefix") or profile.get("claims", {}).get("frame_codes"))
                elif field == "maintenance":
                    c = row["category"]; by_category[c] += 1
                    m["maintenance_categories"][c] = m["maintenance_categories"].get(c, 0) + 1
                else:
                    m["image_rows"] += 1
                    key = image_key(row["source_page"])
                    image_owners[key].add(mid)
                    image_rows[key] += 1
    shared = {k:v for k,v in image_owners.items() if len(v)>1}
    for k,ids in shared.items():
        for mid in ids:
            models[mid]["shared_image_pages"].append(k[0]+k[1])
    families = {"tyres": ("TYRE_WHEEL_APPROVAL","TYRE_SIZE_REFERENCE"), "engine_oil": ("ENGINE_OIL_REFILL_REFERENCE","ENGINE_OIL_CAPACITY_REFERENCE"), "coolant": ("COOLANT_CAPACITY_REFERENCE","COOLING_SYSTEM_TOTAL_CAPACITY_REFERENCE"), "manual_transmission": ("MANUAL_TRANSMISSION_CAPACITY_REFERENCE",), "automatic_transmission": ("AUTOMATIC_TRANSMISSION_CAPACITY_REFERENCE","CVT_FLUID_REFERENCE"), "battery": ("BATTERY_CAPACITY_REFERENCE",)}
    for m in models.values():
        m["missing_candidate_families"] = [f for f,cs in families.items() if not any(c in m["maintenance_categories"] for c in cs)]
        m["release_blockers"] = ["EXACT_VARIANT_APPLICABILITY_NOT_ESTABLISHED", "COMMERCIAL_RIGHTS_NOT_APPROVED", "INDEPENDENT_REVIEW_NOT_RECORDED", "RUNTIME_ACCEPTANCE_NOT_RUN", "IMAGE_ASSET_NOT_RELEASE_APPROVED"]
        if m["shared_image_pages"]: m["release_blockers"].append("SHARED_IMAGE_IDENTITY_RECONCILIATION")
    summary = {"models":len(models),"batches":len(batch_hashes),"source_entry_count":totals["source_entries"],"distinct_source_urls":len(source_urls),"profiles":totals["profiles"],"fitment_rows":totals["fitments"],"maintenance_rows":totals["maintenance"],"image_rows":totals["images"],"maintenance_rows_by_category":dict(sorted(by_category.items())),"models_with_candidate_family":{f:sum(f not in m["missing_candidate_families"] for m in models.values()) for f in families},"models_with_no_config_engine_reported":sum(not m["configurations_with_engine"] for m in models.values()),"fitment_rows_missing_both_part_numbers":sum(m["fitment_missing_both_part_numbers"] for m in models.values()),"fitment_rows_no_engine":sum(m["fitment_no_engine"] for m in models.values()),"fitment_rows_no_explicit_frame":sum(m["fitment_no_explicit_frame"] for m in models.values()),"shared_image_source_pages":len(shared),"models_with_shared_image_pages":sum(bool(m["shared_image_pages"]) for m in models.values()),"models_missing_image_candidates":sum(not m["image_rows"] for m in models.values()),"release_approved_models":0}
    return {"baseline_lfs_sha256":index["baseline"]["lfs_sha256"],"scope":"Structural preflight of existing candidates only. Missing family is a research gap, not proof of applicability; some vehicles do not use that system. No source, rights or safety approval implied.","production_eligible":False,"summary":summary,"batch_sha256":batch_hashes,"records":sorted(models.values(), key=lambda m:(m["priority"],m["model_id"]))}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path)
    args=p.parse_args()
    result=audit()
    if args.output: args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["summary"],indent=2))
