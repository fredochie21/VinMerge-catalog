import json
import unittest
from pathlib import Path

import jsonschema

from scripts.component_fitment_gaps import build_report

ROOT = Path(__file__).resolve().parents[1]


class ComponentFitmentTests(unittest.TestCase):
    def test_all_models_and_reservations(self):
        ledger = json.loads((ROOT / "orchestration/ledger/gap_ledger.json").read_text())
        tasks = [json.loads(p.read_text()) for p in (ROOT / "orchestration/task_queue/tasks").glob("task-*.json")]
        result = build_report(ledger, tasks)
        self.assertEqual(825, len(result["records"]))
        self.assertFalse(result["production_eligible"])
        self.assertTrue(all(r["component_status"] == "gap" for r in result["records"]))
        self.assertIn("NISSAN_SERENA", {r["canonical_model_id"] for r in result["records"]})
        for task in tasks:
            if task["status"] == "queued" and "fluids_engine_trans" in task["slices"]:
                for record in result["records"]:
                    if record["canonical_model_id"] in task["model_ids"]:
                        self.assertIn(task["task_id"], record["active_task_ids"])

    def test_serena_no_hybrid_assumption_or_unreviewed_interchange(self):
        schema = json.loads((ROOT / "schema/vinmerge-installed-component.schema.json").read_text())
        validator = jsonschema.Draft202012Validator(schema)
        candidate = dict(canonical_model_id="NISSAN_SERENA", component_category="gearbox",
                         configuration_scope="factory", engine_code="MR20", transmission_code=None,
                         assembly_number=None, hybrid="unknown", relationship="unknown",
                         status="gap", evidence=[])
        validator.validate(candidate)
        self.assertFalse(validator.is_valid(dict(candidate, status="verified")))
        self.assertFalse(validator.is_valid(dict(candidate, status="verified", hybrid="hybrid",
                                                relationship="direct_replacement", reviewed_by="reviewer",
                                                evidence=[{"source_type":"component_label","source_reference":"synthetic","claim":"label only"}])))
