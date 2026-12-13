#!/usr/bin/env python3
"""Build a research-only, source-linked technical-field candidate overlay.

This does not edit the authoritative 825-model matrix and does not award verification.
Only explicitly named source fields are mapped; descriptive transmission labels and
unlicensed/unverified imagery are not promoted into technical identity fields.
"""
import argparse, hashlib, json, subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_REF = "origin/enrich/evidence-pilot-jdm-2026-12-06"
FIELDS = [
    "vin_wmi", "vin_vds", "vin_position_rules", "chassis_frame_identifiers",
    "manufacturer_model_codes", "engine_codes", "transmission_codes",
    "production_phase_identifiers", "maintenance_intervals", "engine_oil_spec",
    "transmission_fluid_spec", "differential_transfer_fluids", "coolant_spec",
    "brake_fluid_spec", "battery_spec", "tyre_spec", "wheel_spec",
    "vehicle_imagery_rights", "oem_parts_evidence"
]

def read_source(path):
    raw = subprocess.run(["git", "show", f"{SOURCE_REF}:{path}"], check=True,
                         capture_output=True, text=True, encoding="utf-8").stdout
    return json.loads(raw)

def canon(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def has(value):
    return value is not None and value != "" and value != [] and value != {}

def add(rows, model_id, field, ref, value, market=None, scope=None):
    if model_id not in rows or field not in FIELDS or not has(value):
        return
    rows[model_id][field]["evidence"].append({
        "source_ref": ref, "value": value, "market": market, "scope": scope,
        "status": "PENDING_REVIEW_NOT_VERIFIED"
    })

def pick(obj, keys):
    return {k: obj[k] for k in keys if k in obj and has(obj[k])}

def map_maintenance(rows, model_id, ref, rec, market, scope):
    category = str(rec.get("category") or "")
    if any(k in rec for k in ("interval", "intervals", "service_interval", "maintenance_schedule", "service_schedule")):
        add(rows, model_id, "maintenance_intervals", ref, pick(rec, ("interval", "intervals", "service_interval", "maintenance_schedule", "service_schedule")), market, scope)
    if category in ("ENGINE_OIL_REFILL_REFERENCE", "ENGINE_OIL_CAPACITY_REFERENCE"):
        add(rows, model_id, "engine_oil_spec", ref, pick(rec, ("oil_and_filter_l", "oil_only_l", "viscosity_tokens_as_reported", "engine", "capacity_l")), market, scope)
    if category in ("COOLANT_CAPACITY_REFERENCE", "COOLING_SYSTEM_TOTAL_CAPACITY_REFERENCE"):
        add(rows, model_id, "coolant_spec", ref, pick(rec, ("coolant_capacity_l", "cooling_system_including_heater_l", "service_refill_l", "coolant_spec", "coolant_type", "capacity_l")), market, scope)
    if category == "MANUAL_TRANSMISSION_CAPACITY_REFERENCE":
        add(rows, model_id, "transmission_fluid_spec", ref, pick(rec, ("manual_transmission_capacity_l", "transmission_fluid", "gear_oil", "capacity_l", "oil_capacity_l", "service_condition")), market, scope)
    if category == "BATTERY_CAPACITY_REFERENCE":
        add(rows, model_id, "battery_spec", ref, pick(rec, ("battery_capacity_ah", "battery_capacity_ah_by_configuration", "battery_capacity", "battery_spec", "battery_type", "system_voltage_v", "voltage_v")), market, scope)
    if "COOLING" in category or "COOLANT" in category:
        add(rows, model_id, "coolant_spec", ref, pick(rec, ("coolant_capacity_l", "cooling_system_including_heater_l", "service_refill_l", "capacity_l")), market, scope)
    if "ENGINE_OIL" in category:
        add(rows, model_id, "engine_oil_spec", ref, pick(rec, ("oil_and_filter_l", "oil_only_l", "viscosity_tokens_as_reported", "capacity_l", "engine")), market, scope)
    if "TRANSMISSION" in category:
        add(rows, model_id, "transmission_fluid_spec", ref, pick(rec, ("manual_transmission_capacity_l", "transmission_fluid", "gear_oil", "capacity_l", "service_condition")), market, scope)
    if "DIFFERENTIAL" in category or "TRANSFER" in category:
        add(rows, model_id, "differential_transfer_fluids", ref, pick(rec, ("differential_fluid", "transfer_case_fluid", "capacity_l", "service_condition")), market, scope)
    if "BATTERY" in category:
        add(rows, model_id, "battery_spec", ref, pick(rec, ("battery_capacity_ah", "battery_capacity_ah_by_configuration", "battery_capacity", "battery_spec", "system_voltage_v")), market, scope)
    if category == "TYRE_SIZE_REFERENCE":
        add(rows, model_id, "tyre_spec", ref, {k: v for k, v in rec.items() if k not in ("notes", "source_locator")}, market, scope)
    if category == "TYRE_WHEEL_APPROVAL":
        combined = pick(rec, ("raw_tyre_rim_spec_as_reported", "approval_number"))
        add(rows, model_id, "tyre_spec", ref, combined, market, scope)
        add(rows, model_id, "wheel_spec", ref, combined, market, scope)
    groups = {
        "engine_oil_spec": ("engine_oil", "engine_oil_spec", "oil_specification"),
        "transmission_fluid_spec": ("automatic_transmission", "transmission_fluid", "transmission_oil"),
        "differential_transfer_fluids": ("differential", "transfer_case", "differential_fluid", "transfer_fluid"),
        "coolant_spec": ("coolant", "coolant_spec", "coolant_capacity"),
        "brake_fluid_spec": ("brake_fluid", "brake_fluid_spec"),
        "battery_spec": ("battery", "battery_spec"),
        "tyre_spec": ("tyre", "tyres", "tyre_spec", "tyre_size"),
        "wheel_spec": ("wheel", "wheels", "wheel_spec", "wheel_size")
    }
    for field, keys in groups.items():
        val = pick(rec, keys)
        if val:
            add(rows, model_id, field, ref, val, market, scope)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, default=Path("/tmp/vinmerge-technical-field-candidate-overlay-2026-12-11.json"))
    ap.add_argument("--matrix-output", type=Path, default=Path("/tmp/vinmerge-technical-field-matrix-candidate-2026-12-11.json"))
    args = ap.parse_args()
    crosswalk = json.loads((ROOT / "orchestration/ledger/jdm_evidence_pilot_825_crosswalk_2026-12-11.json").read_text(encoding="utf-8"))
    rows = {m["canonical_model_id"]: {f: {"evidence": []} for f in FIELDS} for m in crosswalk["models"]}
    profile_to_model = {}
    profile_lookup = {}
    provenance_by_ref = {}
    fitment_status_counts = Counter()
    fitment_reuse_status_counts = Counter()
    maintenance_status_counts = Counter()
    image_status_counts = Counter()
    image_license_status_counts = Counter()
    fitment_production_eligible_count = 0
    batches = crosswalk["source_evidence_batches"]
    image_candidates = []
    unmapped = {"maintenance": [], "fitments": [], "images": []}
    source_record_counts = Counter()
    mapped_record_counts = Counter()
    maintenance_category_counts = Counter()
    for meta in batches:
        batch = read_source(meta["path"])
        bid = meta["id"]
        for p in batch.get("profiles", []):
            key = p.get("profile_key") or p.get("key")
            mid = p.get("canonical_model_id_candidate")
            if not mid or mid not in rows or not key:
                continue
            profile_to_model[(bid, key)] = mid
            profile_lookup[(bid, key)] = p
            ref = f"{bid}:{key}"
            provenance_by_ref[ref] = pick(p, ("source_ids", "source_id", "source_locator", "source_page", "source_url", "publisher", "source_fact_status", "publication_status", "verification_status", "status", "production_eligible", "license", "licence", "commercial_data_reuse_status"))
            market = p.get("market") or p.get("market_scope")
            scope = p.get("document_scope") or p.get("scope_level")
            claims = p.get("claims") if isinstance(p.get("claims"), dict) else {}
            add(rows, mid, "vin_wmi", ref, pick(p, ("wmi", "manufacturer_wmi_routing")), market, scope)
            add(rows, mid, "vin_vds", ref, pick(p, ("vds", "vds_codes", "vds_pattern")), market, scope)
            add(rows, mid, "vin_position_rules", ref, pick(p, ("vin_position_rules", "vin_structure", "vin_positions")), market, scope)
            add(rows, mid, "chassis_frame_identifiers", ref, pick(p, ("frame_prefix", "frame_codes", "chassis_codes", "chassis_frame_codes")) or pick(claims, ("frame_codes", "chassis_codes", "chassis_frame_codes")), market, scope)
            add(rows, mid, "manufacturer_model_codes", ref, pick(p, ("model_codes", "type_code", "manufacturer_model_codes")) or pick(claims, ("model_codes", "type_code")), market, scope)
            engine = pick(p, ("engine_code", "engine_codes")) or pick(claims, ("engine_code", "engine_codes"))
            if not engine and isinstance(p.get("engine"), str):
                engine = {"engine": p["engine"]}
            if not engine and isinstance(p.get("engine"), dict):
                engine = {"engine": p["engine"]}
            if not engine and isinstance(p.get("engine_options"), list):
                engine = {"engine_options": [x.get("code") for x in p["engine_options"] if isinstance(x, dict) and x.get("code")]}
            add(rows, mid, "engine_codes", ref, engine, market, scope)
            add(rows, mid, "transmission_codes", ref, pick(p, ("transmission_code", "transmission_codes")) or pick(claims, ("transmission_code", "transmission_codes")), market, scope)
            add(rows, mid, "production_phase_identifiers", ref, pick(p, ("generation", "production_period", "model_year")) or pick(claims, ("generation", "production_period", "model_year")), market, scope)
            maintenance_evidence = claims.get("maintenance_evidence")
            if isinstance(maintenance_evidence, dict):
                map_maintenance(rows, mid, ref + ":maintenance", maintenance_evidence, market, scope)
        maintenance_records = (batch.get("maintenance", []) or []) + (batch.get("maintenance_records", []) or []) + (batch.get("service_records", []) or [])
        for rec in maintenance_records:
            source_record_counts["maintenance"] += 1
            maintenance_category_counts[str(rec.get("category") or "UNSPECIFIED")] += 1
            maintenance_status_counts[str(rec.get("status") or "UNSPECIFIED")] += 1
            key = rec.get("profile_key") or rec.get("key")
            mid = rec.get("canonical_model_id") or rec.get("canonical_model_id_candidate") or (rec.get("model_id") if rec.get("model_id") in rows else None) or profile_to_model.get((bid, key))
            if not mid or mid not in rows:
                if len(unmapped["maintenance"]) < 25:
                    unmapped["maintenance"].append({"batch": bid, "profile_key": key, "record_keys": sorted(rec.keys()), "model": mid})
                continue
            mapped_record_counts["maintenance"] += 1
            digest = hashlib.sha256(canon(rec).encode("utf-8")).hexdigest()
            ref = f"{bid}:maintenance:{digest}"
            provenance_by_ref[ref] = pick(rec, ("source_id", "source_locator", "source_page", "source_url", "publisher", "status", "production_eligible", "commercial_data_reuse_status", "condition", "service_condition", "category", "profile_key", "engine", "frame_codes", "from_month", "to_month"))
            tracked = ("maintenance_intervals", "engine_oil_spec", "transmission_fluid_spec", "differential_transfer_fluids", "coolant_spec", "brake_fluid_spec", "battery_spec", "tyre_spec", "wheel_spec")
            before = sum(len(rows[mid][field]["evidence"]) for field in tracked)
            map_maintenance(rows, mid, ref, rec, rec.get("market"), rec.get("scope") or rec.get("document_scope"))
            after = sum(len(rows[mid][field]["evidence"]) for field in tracked)
            if after > before:
                mapped_record_counts["maintenance_with_field_claims"] += 1
            elif len(unmapped["maintenance"]) < 25:
                unmapped["maintenance"].append({"batch": bid, "profile_key": key, "record_keys": sorted(rec.keys()), "category": rec.get("category"), "model": mid, "reason": "no recognized explicit technical field"})
        for rec in batch.get("fitments", []) or []:
            source_record_counts["fitments"] += 1
            fitment_status_counts[str(rec.get("status") or "UNSPECIFIED")] += 1
            fitment_reuse_status_counts[str(rec.get("commercial_data_reuse_status") or "UNSPECIFIED")] += 1
            fitment_production_eligible_count += int(bool(rec.get("production_eligible")))
            key = rec.get("profile_key")
            mid = (rec.get("model_id") if rec.get("model_id") in rows else None) or profile_to_model.get((bid, key))
            if not mid or mid not in rows:
                if len(unmapped["fitments"]) < 25:
                    unmapped["fitments"].append({"batch": bid, "profile_key": key, "record_keys": sorted(rec.keys())})
                continue
            mapped_record_counts["fitments"] += 1
            parts = pick(rec, ("manufacturer_part_number", "oe_reference", "stock_number", "part_number", "quantity", "position"))
            if parts:
                digest = hashlib.sha256(canon(rec).encode("utf-8")).hexdigest()
                ref = f"{bid}:fitment:{digest}"
                provenance_by_ref[ref] = pick(rec, ("source_id", "source_locator", "source_page", "source_url", "publisher", "status", "production_eligible", "commercial_data_reuse_status", "brand", "category", "from_month", "to_month", "engine", "frame_codes", "profile_key", "catalogue_item_id", "catalogue_reference"))
                add(rows, mid, "oem_parts_evidence", ref, parts, rec.get("market"), rec.get("notes"))
            elif len(unmapped["fitments"]) < 25:
                unmapped["fitments"].append({"batch": bid, "profile_key": key, "record_keys": sorted(rec.keys()), "reason": "no recognized part number"})
        for rec in batch.get("images", []) or []:
            source_record_counts["images"] += 1
            image_status_counts[str(rec.get("status") or "UNSPECIFIED")] += 1
            image_license_status_counts[str(rec.get("source_license_status") or "UNSPECIFIED")] += 1
            key = rec.get("profile_key")
            mid = (rec.get("model_id") if rec.get("model_id") in rows else None) or profile_to_model.get((bid, key))
            if not mid:
                if len(unmapped["images"]) < 25:
                    unmapped["images"].append({"batch": bid, "profile_key": key, "record_keys": sorted(rec.keys())})
                continue
            mapped_record_counts["images"] += 1
            image_ref = f"{bid}:image:{hashlib.sha256(canon(rec).encode('utf-8')).hexdigest()}"
            provenance_by_ref[image_ref] = pick(rec, ("creator", "license", "license_url", "source_license_status", "source_page", "image_hash", "scope", "status", "asset_ingested", "production_eligible", "source_id", "source_locator", "model_id"))
            image_candidates.append({
                "canonical_model_id": mid, "source_ref": image_ref,
                "profile_key": key, "creator": rec.get("creator"), "license": rec.get("license"),
                "license_url": rec.get("license_url"), "source_license_status": rec.get("source_license_status"),
                "source_page": rec.get("source_page"), "image_hash": rec.get("image_hash"),
                "scope": rec.get("scope"), "review_status": rec.get("status"),
                "asset_ingested": rec.get("asset_ingested", False), "production_eligible": rec.get("production_eligible", False)
            })
    for model_fields in rows.values():
        for field in FIELDS:
            for item in model_fields[field]["evidence"]:
                item["provenance"] = provenance_by_ref.get(item["source_ref"], {})
            seen = set()
            unique_evidence = []
            for item in model_fields[field]["evidence"]:
                marker = (item["source_ref"], canon(item["value"]))
                if marker not in seen:
                    seen.add(marker)
                    unique_evidence.append(item)
            model_fields[field]["evidence"] = unique_evidence
    field_summary = {}
    for field in FIELDS:
        models_with = [mid for mid, fs in rows.items() if fs[field]["evidence"]]
        refs = sum(len(fs[field]["evidence"]) for fs in rows.values())
        field_summary[field] = {"models_with_candidate_evidence": len(models_with), "candidate_source_refs": refs}
        for mid, fs in rows.items():
            evidence = fs[field]["evidence"]
            fs[field] = {
                "status": "CANDIDATE_EVIDENCE_PENDING_REVIEW" if evidence else "NO_EXPLICIT_CANDIDATE_FIELD",
                "source_refs": sorted({x["source_ref"] for x in evidence}),
                "candidate_value_count": len({canon(x["value"]) for x in evidence}),
                "market_scopes": sorted({str(x["market"]) for x in evidence if x["market"]}),
                "evidence": evidence
            }
    result = {
        "schema_version": "1.0.0",
        "status": "RESEARCH_OVERLAY_NOT_AUTHORITATIVE_MATRIX",
        "source_branch": SOURCE_REF,
        "canonical_models": len(rows),
        "tracked_fields": len(FIELDS),
        "field_summary": field_summary,
        "image_candidates_pending_review": {"count": len(image_candidates), "rights_cleared_count": sum(x["source_license_status"] == "LICENSE_CLEARED" and x["review_status"] == "VERIFIED" for x in image_candidates), "records": image_candidates},
        "source_record_counts": dict(source_record_counts),
        "mapped_record_counts": dict(mapped_record_counts),
        "maintenance_category_counts": dict(maintenance_category_counts),
        "maintenance_status_counts": dict(maintenance_status_counts),
        "fitment_status_counts": dict(fitment_status_counts),
        "fitment_reuse_status_counts": dict(fitment_reuse_status_counts),
        "fitment_production_eligible_records": fitment_production_eligible_count,
        "image_status_counts": dict(image_status_counts),
        "image_license_status_counts": dict(image_license_status_counts),
        "unmapped_record_examples": unmapped,
        "models": [{"canonical_model_id": mid, "fields": fs} for mid, fs in sorted(rows.items())],
        "policy": "This overlay records explicitly named source claims and their exact batch/profile references only. It does not change the authoritative field matrix, certify market applicability, create fitment, clear image rights or approve customer-facing release. Descriptive transmission labels are deliberately excluded from transmission_codes."
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    matrix_path = ROOT / "orchestration/ledger/field_completion_matrix_825_2026-12-11.json"
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    candidate_matrix = json.loads(json.dumps(matrix))
    candidate_matrix["schema_version"] = "1.0.0"
    candidate_matrix["status"] = "CANDIDATE_OVERLAY_NOT_AUTHORITATIVE"
    candidate_matrix["authoritative_matrix_path"] = "orchestration/ledger/field_completion_matrix_825_2026-12-11.json"
    candidate_matrix["authoritative_matrix_sha256"] = hashlib.sha256(matrix_path.read_bytes()).hexdigest()
    candidate_matrix["candidate_field_summary"] = field_summary
    candidate_matrix["candidate_overlay_path"] = str(args.output)
    candidate_matrix["production_eligible"] = False
    candidate_matrix["policy"] = "Original status, source_refs and field_value_count are preserved unchanged. New evidence candidates are stored only in candidate_source_refs, candidate_value_count and candidate_market_scopes. This is not the authoritative matrix and cannot be promoted without independent claim-level and market/configuration review."
    for model in candidate_matrix["models"]:
        mid = model["canonical_model_id"]
        for field in FIELDS:
            candidate = rows[mid][field]
            target = model["fields"][field]
            target["candidate_status"] = candidate["status"]
            target["candidate_source_refs"] = candidate["source_refs"]
            target["candidate_value_count"] = candidate["candidate_value_count"]
            target["candidate_market_scopes"] = candidate["market_scopes"]
    args.matrix_output.parent.mkdir(parents=True, exist_ok=True)
    args.matrix_output.write_text(json.dumps(candidate_matrix, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps({"output": str(args.output), "candidate_matrix_output": str(args.matrix_output), "canonical_models": len(rows), "field_summary": field_summary,
                      "image_candidates": len(image_candidates), "source_record_counts": dict(source_record_counts),
                      "mapped_record_counts": dict(mapped_record_counts), "maintenance_category_counts": dict(maintenance_category_counts),
                      "maintenance_status_counts": dict(maintenance_status_counts), "fitment_status_counts": dict(fitment_status_counts),
                      "fitment_reuse_status_counts": dict(fitment_reuse_status_counts), "fitment_production_eligible_records": fitment_production_eligible_count,
                      "image_status_counts": dict(image_status_counts), "image_license_status_counts": dict(image_license_status_counts),
                      "unmapped_record_examples": unmapped}, indent=2))

if __name__ == "__main__":
    main()
