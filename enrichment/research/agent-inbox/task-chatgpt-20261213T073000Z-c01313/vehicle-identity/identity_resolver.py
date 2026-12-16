"""Research-only generalized vehicle identifier resolver.

No exact VIN allow-list, no network calls, no fitment authority. Manufacturer
patterns are data-driven in identity_records.json. Unknowns fail closed.
"""
from __future__ import annotations
import json
import re
from pathlib import Path

_DATA = json.loads(Path(__file__).with_name("identity_records.json").read_text(encoding="utf-8"))
VIN_RE = re.compile(r"^[A-HJ-NPR-Z0-9]{17}$")
SEPARATORS_RE = re.compile(r"[\s-]+")


def _invalid(raw: str, reason: str) -> dict:
    return {"input": raw, "status": "INVALID", "identity_level": "NONE",
            "reason": reason, "exact_build_resolved": False}


def normalize_identifier(raw: str) -> str:
    if not isinstance(raw, str):
        raise ValueError("identifier must be text")
    value = raw.strip().upper()
    if not value:
        raise ValueError("identifier is empty")
    if not re.fullmatch(r"[A-Z0-9\s-]+", value):
        raise ValueError("only ASCII letters, digits, spaces and hyphens are accepted")
    return SEPARATORS_RE.sub("", value)


def resolve_identifier(raw: str) -> dict:
    try:
        value = normalize_identifier(raw)
    except ValueError as exc:
        return _invalid(str(raw), str(exc))

    # Standard VIN path: only 17-character VINs with the standard VIN alphabet.
    if len(value) == 17:
        if not VIN_RE.fullmatch(value):
            return _invalid(raw, "17-character VIN contains forbidden characters or invalid syntax")
        wmi, vds = value[:3], value[3:9]
        base = {
            "input": raw, "normalized": value, "identifier_type": "VIN",
            "wmi": wmi, "vds_standard_4_to_8": value[3:8],
            "manufacturer_descriptor_4_to_9": value[3:9],
            "position_9_value": value[8], "position_10_value": value[9],
            "position_11_value": value[10], "serial": value[11:],
            "position_9_interpretation": "MARKET_AND_MANUFACTURER_SPECIFIC_NOT_ASSUMED_TO_BE_CHECK_DIGIT",
            "exact_build_resolved": False
        }
        for rule in _DATA["vin_type_code_rules"]:
            start, end = rule["type_code_slice_zero_based"]
            code = value[start:end]
            if wmi in rule["wmi"] and code == rule["type_code"]:
                profile = next(p for p in _DATA["profiles"] if p["profile_id"] == rule["profile_id"])
                return {**base, "status": "TYPE_CODE_SUPPORTED_BUILD_PENDING",
                        "identity_level": rule["identity_level"], "rule_id": rule["rule_id"],
                        "manufacturer": rule["manufacturer"], "type_code": rule.get("display_type_code", code),
                        "canonical_model_id": profile["canonical_model_id"], "profile_id": profile["profile_id"],
                        "variant_resolution": "TYPE_CODE_ONLY", "profile": profile}
        for rule in _DATA["vin_descriptor_rules"]:
            start = value[3:7]
            if wmi in rule["wmi"] and start in rule["vds_prefixes"]:
                profile = next(p for p in _DATA["profiles"] if p["profile_id"] == rule["profile_id"])
                engine_code = value[rule["engine_code_position_zero_based"]]
                year_code = value[rule["model_year_code_position_zero_based"]]
                steering_code = value[rule["steering_transmission_code_position_zero_based"]]
                return {**base, "status": "VIN_DESCRIPTOR_SUPPORTED_BUILD_PENDING",
                        "identity_level": rule["identity_level"], "rule_id": rule["rule_id"],
                        "manufacturer": rule["manufacturer"], "model_family_code": profile["series"],
                        "canonical_model_id": profile["canonical_model_id"], "profile_id": profile["profile_id"],
                        "engine_code": engine_code, "engine_candidate": rule["engine_code_map"].get(engine_code),
                        "model_year": rule["model_year_code_map"].get(year_code),
                        "steering_transmission_code": steering_code,
                        "steering_transmission_candidate": rule["steering_transmission_code_map"].get(steering_code),
                        "variant_resolution": "DESCRIPTOR_LEVEL_ONLY", "profile": profile}
        return {**base, "status": "UNRESOLVED_STANDARD_VIN", "identity_level": "VIN_STRUCTURE_ONLY",
                "reason": "No supported WMI/VDS/type-code rule; do not guess or broaden to make-only stock."}

    # A registered WMI with a non-17-character value is a malformed VIN, not a JDM frame.
    known_wmis = {w for rule in _DATA["vin_type_code_rules"] for w in rule["wmi"]}
    known_wmis.update(w for rule in _DATA["vin_descriptor_rules"] for w in rule["wmi"])
    if len(value) != 17 and len(value) >= 3 and value[:3] in known_wmis:
        return _invalid(raw, "registered standard VIN WMI requires exactly 17 characters")

    # Explicitly distinct namespaces must never be treated as aliases.
    for blocked in sorted(_DATA["blocked_distinct_prefixes"], key=lambda x: len(x["prefix"]), reverse=True):
        if value.startswith(blocked["prefix"]):
            return {"input": raw, "normalized": value, "identifier_type": "JDM_FRAME",
                    "status": "DISTINCT_PREFIX_NOT_ALIAS", "identity_level": "NONE",
                    "prefix": blocked["prefix"], "not_alias_of": blocked["not_alias_of"],
                    "reason": blocked["reason"], "exact_build_resolved": False}

    # JDM chassis path: longest-prefix match, never send these to standard VIN decoding.
    for rule in sorted(_DATA["jdm_chassis_rules"], key=lambda x: len(x["prefix"]), reverse=True):
        if not value.startswith(rule["prefix"]):
            continue
        serial = value[len(rule["prefix"]):]
        min_len, max_len = rule["serial_length"]
        if serial and (not serial.isdigit() or not min_len <= len(serial) <= max_len):
            return _invalid(raw, "JDM chassis serial must be numeric and within the prefix-specific length")
        profile = next(p for p in _DATA["profiles"] if p["profile_id"] == rule["profile_id"])
        frame_range_status = "NOT_SPECIFIED"
        model_year = None
        if serial and rule.get("serial_year_ranges"):
            number = int(serial)
            matching_years = [
                item["model_year"] for item in rule["serial_year_ranges"]
                if any(lo <= number <= hi for lo, hi in item["ranges"])
            ]
            if len(matching_years) == 1:
                model_year = matching_years[0]
                frame_range_status = "WITHIN_PUBLISHED_YEAR_RANGE"
            elif len(matching_years) > 1:
                frame_range_status = "AMBIGUOUS_PUBLISHED_YEAR_RANGE"
            else:
                frame_range_status = "NOT_IN_PUBLISHED_YEAR_RANGES"
        if serial and rule.get("serial_range"):
            number = int(serial)
            lo, hi = rule["serial_range"]["from"], rule["serial_range"]["to"]
            frame_range_status = "WITHIN_PUBLISHED_RANGE" if lo <= number <= hi else "OUTSIDE_PUBLISHED_RANGE"
            if frame_range_status == "OUTSIDE_PUBLISHED_RANGE":
                return {"input": raw, "normalized": value, "identifier_type": "JDM_FRAME",
                        "status": "FRAME_RANGE_CONFLICT_REQUIRES_REVIEW", "identity_level": "NONE",
                        "prefix": rule["prefix"], "serial": serial, "frame_range_status": frame_range_status,
                        "canonical_model_id": profile["canonical_model_id"], "profile_id": profile["profile_id"],
                        "exact_build_resolved": False}
        status = "FAMILY_ONLY" if not serial else ("FRAME_RANGE_CONFIRMED" if frame_range_status == "WITHIN_PUBLISHED_RANGE" else "CHASSIS_FAMILY_SUPPORTED_BUILD_PENDING")
        return {"input": raw, "normalized": value, "identifier_type": "JDM_FRAME",
                "status": status, "identity_level": rule["identity_level"],
                "manufacturer": rule["manufacturer"], "prefix": rule["prefix"], "serial": serial or None,
                "frame_range_status": frame_range_status, "model_year": model_year,
                "canonical_model_id": profile["canonical_model_id"],
                "profile_id": profile["profile_id"], "variant_resolution": "FAMILY_ONLY_VARIANT_PENDING",
                "exact_build_resolved": False, "profile": profile}

    return {"input": raw, "normalized": value, "identifier_type": "UNSUPPORTED_NON_VIN",
            "status": "UNRESOLVED_UNSUPPORTED_NAMESPACE", "identity_level": "NONE",
            "reason": "Not a standard 17-character VIN and no curated JDM chassis prefix matched.",
            "exact_build_resolved": False}
