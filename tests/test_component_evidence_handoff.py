import json
import unittest
from pathlib import Path

from scripts.component_evidence_handoff import handoff
from scripts.component_fitment_gaps import build_report

ROOT = Path(__file__).resolve().parents[1]


class ComponentEvidenceHandoffTests(unittest.TestCase):
    def test_real_serena_factory_manual_is_not_exact_installed_fitment(self):
        lead = json.loads((ROOT / "enrichment/installed-components/nissan-serena-c26-factory-fluid-candidate.json").read_text())
        result = handoff([lead], {"NISSAN_SERENA"})
        self.assertFalse(result["production_eligible"])
        self.assertEqual([], result["pending_dds_records"])
        self.assertEqual(1, len(result["gaps"]))
        ledger = json.loads((ROOT / "orchestration/ledger/gap_ledger.json").read_text())
        report = build_report(ledger, [], [lead])
        self.assertEqual(825, len(report["records"]))
        serena = next(r for r in report["records"] if r["canonical_model_id"] == "NISSAN_SERENA")
        self.assertEqual("evidence_pending_review", serena["component_status"])

    def test_exact_scope_yields_pending_record_not_promotion(self):
        record = dict(canonical_model_id="NISSAN_SERENA", component_category="gearbox", configuration_scope="donor",
                      manufacturer="TEST", engine_code="MR20", transmission_code="TEST-H", assembly_number="TEST-A",
                      hybrid="hybrid", relationship="identity_only", status="pending_review",
                      constraints=dict(market="TEST", production_range="TEST", drivetrain="TEST", hybrid_architecture="TEST"),
                      maintenance=dict(fluid_specification="TEST", capacity="TEST", capacity_basis="service_fill", procedure_reference="TEST"),
                      evidence=[dict(source_type="manufacturer_service_manual", source_reference="https://example.com/test", claim="synthetic")])
        result = handoff([record], {"NISSAN_SERENA"})
        self.assertEqual(1, len(result["pending_dds_records"]))
        self.assertEqual("maintenance", result["pending_dds_records"][0]["kind"])
        self.assertTrue(result["review_required"])
        self.assertFalse(result["production_eligible"])
