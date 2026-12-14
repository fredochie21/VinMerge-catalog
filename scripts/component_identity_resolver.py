"""Review-only gearbox sourcing resolver over component identity records.

Never returns an approved interchange: at most a candidate plus the open questions.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RECORDS = ROOT / "enrichment/component-identity/nissan-serena-mr20.records.json"


def load_records(path=RECORDS):
    return json.loads(Path(path).read_text(encoding="utf-8"))["records"]


CONFIRM_STEPS = ["customer supplies photo of gearbox label/casting and VIN/chassis number",
                 "confirm drivetrain (2WD/4WD), idle-stop/S-Hybrid and any gearbox swap",
                 "supplier quotes against the confirmed code/assembly number, subject to fitment confirmation"]


def resolve_gearbox(query, records=None):
    out = _resolve(query, records)
    out["next_action"] = "do_not_offer" if out["outcome"] == "reject" else "confirm_component_then_quote"
    out["confirmation_steps"] = [] if out["outcome"] == "reject" else CONFIRM_STEPS
    out["fitment_claim"] = "none"
    return out


def _resolve(query, records=None):
    """query keys: model, engine_code, generation, drivetrain, idle_stop, hybrid, scope, label_code."""
    records = records if records is not None else load_records()
    questions = []
    q = {k: v for k, v in query.items() if v not in (None, "")}

    if q.get("hybrid") == "series_e_power" or str(q.get("engine_code", "")).upper() in {"HR12DE", "HR14DDE"}:
        return {"outcome": "reject", "reason": "e-POWER series hybrid is not an MR20 configuration",
                "candidates": [], "open_questions": [], "approved_interchange": False}

    for key in ("generation", "drivetrain", "idle_stop", "scope"):
        if key not in q:
            questions.append(key)
    if q.get("scope") in (None, "installed_unverified", "donor") or q.get("scope") == "swapped":
        questions.append("installed_component_label_or_assembly_number")

    if q.get("scope") in ("installed_unverified", "swapped", "donor"):
        # Factory data must not be inherited by an installed/swapped component.
        return {"outcome": "need_identification", "reason": "installed component identity is independent of the vehicle VIN",
                "candidates": [], "open_questions": sorted(set(questions) | {"oem_assembly_number"}),
                "approved_interchange": False}

    cands = [r["record_id"] for r in records
             if r["component_category"] == "gearbox" and r["configuration_scope"] == "factory"
             and (not q.get("generation") or r["applicability"]["generation"] == q["generation"])]
    outcome = "candidate_only" if cands and not questions else "need_more_info"
    return {"outcome": outcome, "reason": "no OEM assembly number established",
            "candidates": cands if outcome == "candidate_only" else [], "open_questions": sorted(set(questions)),
            "approved_interchange": False}
