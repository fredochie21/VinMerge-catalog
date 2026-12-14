import copy
import json
import unittest
from pathlib import Path

from scripts.component_identity_resolver import load_records
from scripts.component_identity_to_dds_intake import build_intake

ROOT = Path(__file__).resolve().parents[1]
COVERAGE = ROOT / "enrichment/component-identity/nissan-nonreserved.coverage.json"
TS = "2026-12-14T00:00:00Z"

# Mirror of the PR #70 ReviewedComponentEvidence::submit field rules (required keys / enums).
COMMON_KEYS = {"manufacturer", "component_category", "component_code", "assembly_number", "hybrid", "kind",
               "canonical_model_id", "scope", "evidence"}
SOURCE_TYPES = {"manufacturer", "manufacturer_parts_catalogue", "manufacturer_service_manual", "reviewed_technical_source"}


def synthetic_record():
    """Clearly synthetic: fake code/assembly, never a catalogue claim."""
    return {
        "record_id": "CID-SYNTHETIC-TEST-GEARBOX", "canonical_model_id": "NISSAN_SERENA", "component_category": "gearbox",
        "configuration_scope": "factory", "sourcing_action": "quote_verified",
        "identity": {"manufacturer": "SYNTH", "family_code": "SYN-001", "manufacturer_alias_codes": [],
                     "engine_code": "SYNENG", "oem_assembly_numbers": ["SYN-ASM-0"]},
        "applicability": {"generation": "S1", "production_range": "2000-2001", "drivetrain": "2WD", "idle_stop": "no", "market": "Test"},
        "hybrid": "mild_s_hybrid", "interchange": {"relationship": "candidate", "criteria_required": ["x"]},
        "confidence": "manufacturer_lead", "review_status": "pending_review",
        "evidence": [{"source_type": "manufacturer", "source_reference": "https://example.invalid/synthetic", "claim": "synthetic"},
                     {"source_type": "secondary_web", "source_reference": "https://example.invalid/blog", "claim": "dropped"}],
        "intake_extension": {"controller": "c", "connectors": "k", "mounts": "m", "ratio": "r",
                             "maintenance": {"fluid_specification": "F", "capacity": "1 L", "capacity_basis": "drain_refill",
                                             "procedure_reference": "p"},
                             "replacement": {"manufacturer": "SYNTH", "code": "SYN-002", "assembly_number": "SYN-ASM-1",
                                             "hybrid": "hybrid", "relationship": "conditional"}},
    }


class DdsIntakeMappingTests(unittest.TestCase):
    def test_serena_records_never_become_intake_payloads(self):
        out = build_intake(load_records(), "abc", TS)
        self.assertFalse(out["production_eligible"])
        self.assertTrue(out["review_required"])
        self.assertEqual([], out["pending_dds_records"])
        self.assertEqual(4, len(out["research_cases"]))  # e-POWER exclusion yields no case
        self.assertEqual(5, len(out["gaps"]))
        blocking = {g["record_id"]: g["blocking"] for g in out["gaps"]}
        self.assertIn("assembly_number", blocking["CID-NISSAN_SERENA-C26-GEARBOX-CVT-JF011E"])
        # The Nissan handbook is a trusted HTTPS source (fluid data only), so the source is not the blocker.
        self.assertNotIn("trusted_https_source", blocking["CID-NISSAN_SERENA-C26-GEARBOX-CVT-JF011E"])
        self.assertIn("hybrid_binary_state", blocking["CID-NISSAN_SERENA-C26-GEARBOX-CVT-JF011E"])
        self.assertIn("trusted_https_source", blocking["CID-NISSAN_SERENA-C26-HYBRID-S_HYBRID"])
        self.assertEqual(["excluded_configuration"], blocking["CID-NISSAN_SERENA-EXCL-E_POWER"])
        for case in out["research_cases"]:
            self.assertEqual("unresolved_fitment", case["trigger"])
            self.assertEqual("review_required", case["status"])
            self.assertEqual("none", case["request"]["fitment_claim"])
            self.assertEqual(3, len(case["request"]["confirmation_steps"]))
            self.assertTrue({"name", "email", "phone", "vin", "chassis_number"}.isdisjoint(case["request"]))

    def test_synthetic_record_maps_to_valid_pr70_payloads(self):
        out = build_intake([synthetic_record()], "abc", TS)
        self.assertEqual(2, len(out["pending_dds_records"]))
        kinds = {p["kind"] for p in out["pending_dds_records"]}
        self.assertEqual({"maintenance", "interchange"}, kinds)
        for p in out["pending_dds_records"]:
            self.assertTrue(COMMON_KEYS <= set(p))
            self.assertIn(p["hybrid"], ("hybrid", "non_hybrid"))
            self.assertEqual("hybrid", p["hybrid"])
            self.assertEqual("mild hybrid (S-Hybrid ECO motor)", p["scope"]["hybrid_architecture"])
            self.assertEqual(1, len(p["evidence"]))  # secondary web dropped
            for e in p["evidence"]:
                self.assertIn(e["source_type"], SOURCE_TYPES)
                self.assertTrue(e["source_reference"].startswith("https://"))
        inter = [p for p in out["pending_dds_records"] if p["kind"] == "interchange"][0]
        self.assertEqual("conditional", inter["relationship"])
        self.assertEqual([], out["research_cases"])

    def test_negative_cases_fall_back_to_research(self):
        base = synthetic_record()
        variants = {
            "unknown_hybrid": lambda r: r.update(hybrid="unknown"),
            "no_assembly": lambda r: r["identity"].update(oem_assembly_numbers=[]),
            "secondary_only": lambda r: r.update(evidence=[r["evidence"][1]]),
            "differential": lambda r: r.update(component_category="differential"),
            "unknown_drivetrain": lambda r: r["applicability"].update(drivetrain="unknown"),
            "installed_scope": lambda r: r.update(configuration_scope="installed_unverified"),
        }
        for name, mutate in variants.items():
            with self.subTest(name):
                rec = copy.deepcopy(base)
                mutate(rec)
                out = build_intake([rec], None, TS)
                self.assertEqual([], out["pending_dds_records"])
                self.assertEqual(1, len(out["research_cases"]))

    def test_direct_replacement_cannot_cross_hybrid(self):
        rec = synthetic_record()
        rec["intake_extension"]["replacement"].update(relationship="direct_replacement", hybrid="non_hybrid")
        kinds = [p["kind"] for p in build_intake([rec], None, TS)["pending_dds_records"]]
        self.assertEqual(["maintenance"], kinds)

    def test_nissan_coverage_manifest_respects_reservations(self):
        m = json.loads(COVERAGE.read_text(encoding="utf-8"))
        ids = {x["canonical_model_id"] for x in m["models"]}
        reserved = {x["canonical_model_id"] for x in m["excluded_reserved"]}
        self.assertIn("NISSAN_X_TRAIL", reserved)
        self.assertFalse(ids & reserved)
        self.assertNotIn("NISSAN_SERENA", ids)  # detailed records exist
        for task in (ROOT / "orchestration/task_queue/tasks").glob("task-*.json"):
            self.assertFalse(ids & set(json.loads(task.read_text(encoding="utf-8"))["model_ids"]), task.name)
        self.assertTrue(all(x["status"] == "gap" and x["confidence"] == "unverified" for x in m["models"]))
        self.assertFalse(m["production_eligible"])


if __name__ == "__main__":
    unittest.main()
