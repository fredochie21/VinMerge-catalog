import json
import unittest
from pathlib import Path

from scripts.component_identity_resolver import RECORDS, load_records, resolve_gearbox

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "schema/vinmerge-component-identity.schema.json"
FIXTURE = ROOT / "tests/fixtures/serena_gearbox_journey.json"


class SerenaComponentIdentityTests(unittest.TestCase):
    def test_journey_fixtures(self):
        for case in json.loads(FIXTURE.read_text(encoding="utf-8"))["cases"]:
            with self.subTest(case["id"]):
                out = resolve_gearbox(case["query"])
                exp = case["expect"]
                self.assertEqual(exp["outcome"], out["outcome"])
                self.assertEqual(exp["candidates"], out["candidates"])
                self.assertFalse(out["approved_interchange"])
                self.assertEqual("none", out["fitment_claim"])
                self.assertEqual("do_not_offer" if exp["outcome"] == "reject" else "confirm_component_then_quote", out["next_action"])
                for q in exp["open_questions_include"]:
                    self.assertIn(q, out["open_questions"])

    def test_records_conservative(self):
        data = json.loads(RECORDS.read_text(encoding="utf-8"))
        self.assertFalse(data["production_eligible"])
        for r in data["records"]:
            self.assertNotEqual("verified", r["review_status"], r["record_id"])
            self.assertNotEqual("direct_replacement", r["interchange"]["relationship"])
            self.assertNotEqual("verified_oem", r["confidence"])
            self.assertTrue(r["evidence"])

    def test_schema_validation_if_available(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not installed")
        v = jsonschema.Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))
        recs = load_records()
        for r in recs:
            v.validate(r)
        bad = dict(recs[1], review_status="verified")
        self.assertFalse(v.is_valid(bad))
        bad2 = dict(recs[1], interchange={"relationship": "direct_replacement", "criteria_required": ["x"]})
        self.assertFalse(v.is_valid(bad2))


if __name__ == "__main__":
    unittest.main()
