"""Offline positive/negative tests; unittest requires no paid service."""
import copy, hashlib, json, unittest
from pathlib import Path
from validate_checkpoint import HERE, load, validate
ROOT = HERE.parents[3]
TASK = load(ROOT/"orchestration/task_queue/tasks/task-chatgpt-20261212T100731Z-a3c91e.json")
LEDGER = load(ROOT/"orchestration/ledger/gap_ledger.json")
SCHEMA = load(HERE/"checkpoint_schema.json")
PAYLOAD = load(HERE/"configurations.json")
MANIFEST = load(HERE/"manifest.json")
RESERVATION = "beaa34c66e719ba1d8df82e695d37dcbb05edb97"

class PilotTests(unittest.TestCase):
    def setUp(self):
        self.p = copy.deepcopy(PAYLOAD)
        self.m = copy.deepcopy(MANIFEST)
    def errors(self, force_digest=True):
        raw = (json.dumps(self.p,indent=2,ensure_ascii=False)+"\n").encode()
        if force_digest:
            self.m["payload_sha256"] = hashlib.sha256(raw).hexdigest()
        return validate(self.p,self.m,TASK,LEDGER,raw,SCHEMA,RESERVATION)
    def test_real_checkpoint(self):
        self.assertEqual(validate(PAYLOAD,MANIFEST,TASK,LEDGER,(HERE/"configurations.json").read_bytes(),SCHEMA,RESERVATION),[])
    def test_tampered_hash(self):
        self.p["profiles"][0]["configuration"]["engine_power_kw"] = 34
        self.assertIn("payload digest mismatch",self.errors(False))
    def test_scope(self):
        self.p["model_ids"][0] = "TOYOTA_CROWN"
        self.assertIn("scope mismatch",self.errors())
    def test_unknown_canonical_id(self):
        self.p["model_ids"][0] = "FAKE_MODEL"
        self.assertIn("canonical membership/slice mismatch",self.errors())
    def test_missing_provenance(self):
        self.p["profiles"][0]["source_id"] = "missing"
        self.assertIn("missing/inapplicable provenance",self.errors())
    def test_wrong_source_host(self):
        self.p["sources"]["acty"]["url"] = "https://example.com/"
        self.assertTrue(any(e.startswith("schema:") for e in self.errors()))
    def test_duplicate_id(self):
        self.p["profiles"].append(copy.deepcopy(self.p["profiles"][0]))
        self.assertIn("duplicate profile ID",self.errors())
    def test_semantic_replay_changed_id_and_source_alias(self):
        rec = copy.deepcopy(self.p["profiles"][0]); rec["profile_id"] += "_ALIAS"
        self.p["sources"]["alias"] = copy.deepcopy(self.p["sources"]["acty"])
        rec["source_id"] = "alias"; rec["configuration"]["transmission_description"] = " 5-Speed  MANUAL "
        self.p["profiles"].append(rec)
        self.assertIn("semantic duplicate configuration identity",self.errors())
    def test_conflicting_grade_configuration(self):
        rec = copy.deepcopy(self.p["profiles"][0]); rec["profile_id"] += "_CONFLICT"
        rec["configuration"]["transmission_description"] += " other"
        self.p["profiles"].append(rec)
        self.assertIn("overlapping grade configuration",self.errors())
    def test_invalid_promotion(self):
        self.p["profiles"][0]["production_eligible"] = True
        self.assertTrue(any(e.startswith("schema:") for e in self.errors()))
    def test_manifest_promotion(self):
        self.m["authoritative_completion_credit"] = 1
        self.assertIn("manifest attempts promotion",self.errors())
    def test_missing_model(self):
        self.p["profiles"] = [x for x in self.p["profiles"] if x["canonical_model_id"] != "HONDA_ACTY"]
        self.assertIn("missing model checkpoint",self.errors())
    def test_manifest_wrong_reservation(self):
        self.p["reservation_commit"] = "0"*40
        self.m["reservation_commit"] = "0"*40
        self.assertIn("reservation pointer mismatch",self.errors())
    def test_incorrect_counts(self):
        self.m["counts"]["profiles"] = 20
        self.assertIn("manifest counts mismatch",self.errors())
if __name__=="__main__":
    unittest.main(verbosity=2)
