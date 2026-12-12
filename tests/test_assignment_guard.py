"""Regression checks for overlapping tasks, protected reservations and replay."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "orchestration" / "task_queue"))
sys.path.insert(0, str(ROOT / "orchestration" / "conflict_detection"))
from assignment_guard import assignment_errors, PROTECTED_MODEL_TASKS
import queue_manager as qm
from conflict_check import apply_submission

GEMINI = "task-gemini-20261210T063739Z-ffe45f"


def task(tid, mids, slices, status="queued", agent="chatgpt"):
    return {"task_id": tid, "agent_id": agent, "status": status,
            "model_ids": mids, "slices": slices}


class AssignmentGuardTests(unittest.TestCase):
    def test_overlapping_active_tasks(self):
        for status in ("queued", "claimed", "in_progress", "checkpoint", "awaiting_review", "failed"):
            with self.subTest(status=status):
                a = task("a", ["CX5"], ["fluids"], status)
                b = task("b", ["CX5"], ["fluids"])
                self.assertTrue(any("Overlapping active assignment" in e for e in assignment_errors([a,b])))

    def test_disjoint_model_or_slice(self):
        a = task("a", ["CX5"], ["fluids"])
        b = task("b", ["CX5"], ["tyres"])
        c = task("c", ["DEMIO"], ["fluids"])
        self.assertEqual(assignment_errors([a,b,c]), [])

    def test_reserved_gemini_blocks_different_slice(self):
        reserved = task(GEMINI, sorted(PROTECTED_MODEL_TASKS[GEMINI]), ["fluids_engine_trans"], agent="gemini")
        other = task("a", ["ALFA_ROMEO_147"], ["battery_spec"])
        self.assertTrue(any("Protected model reservation" in e for e in assignment_errors([reserved,other])))

    def test_protected_reservation_survives_missing_or_cancelled_task(self):
        other = task("a", ["AUDI_A1"], ["battery_spec"])
        self.assertTrue(any("Protected model reservation" in e for e in assignment_errors([other])))
        reserved = task(GEMINI, sorted(PROTECTED_MODEL_TASKS[GEMINI]), ["fluids_engine_trans"], "cancelled", "gemini")
        self.assertTrue(any("Protected model reservation" in e for e in assignment_errors([reserved,other])))

    def test_terminal_releases_scope(self):
        for status in ("completed", "cancelled"):
            a = task("a", ["CX5"], ["fluids"], status)
            b = task("b", ["CX5"], ["fluids"])
            self.assertEqual(assignment_errors([a,b]), [])

    def test_duplicates_and_unknown_scope(self):
        ledger = {"records": [{"canonical_model_id":"CX5","slices":{"fluids":{}}}]}
        a = task("a", ["CX5","CX5","FAKE"], ["fluids","unknown"])
        errs = assignment_errors([a], ledger)
        self.assertTrue(any("duplicate" in e for e in errs))
        self.assertTrue(any("unknown canonical model" in e for e in errs))
        self.assertTrue(any("unknown ledger slice" in e for e in errs))

    def test_ci_validator_rejects_overlapping_queued_files(self):
        from unittest.mock import patch
        sys.path.insert(0, str(ROOT / "orchestration" / "validation"))
        import deterministic_validator as dv
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            schema = root / "schema.json"
            schema.write_text(json.dumps({"type":"object"}))
            for tid in ("task-a", "task-b"):
                (root/f"{tid}.json").write_text(json.dumps(task(tid, ["CX5"], ["fluids"])))
            with patch.object(dv,"QUEUE_DIR",root), patch.object(dv,"QUEUE_SCHEMA",schema), patch.object(dv,"LEDGER_FILE",root/"absent.json"):
                self.assertTrue(any("Overlapping active assignment" in e for e in dv.validate_task_files()))

    def test_create_rejects_overlap_before_write(self):
        saved = qm.QUEUE_DIR, qm.ARCHIVE_DIR, qm.REGISTRY_FILE
        try:
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                qm.QUEUE_DIR, qm.ARCHIVE_DIR, qm.REGISTRY_FILE = root/"tasks", root/"archive", root/"agents.json"
                qm.REGISTRY_FILE.write_text(json.dumps({"agents":[{"id":"gemini","status":"active"},{"id":"chatgpt","status":"active"}]}))
                qm.create_task("gemini", ["CX5"], ["fluids"])
                with self.assertRaisesRegex(RuntimeError, "Overlapping active assignment"):
                    qm.create_task("chatgpt", ["CX5"], ["fluids"])
                self.assertEqual(len(list(qm.QUEUE_DIR.glob("task-*.json"))), 1)
        finally:
            qm.QUEUE_DIR, qm.ARCHIVE_DIR, qm.REGISTRY_FILE = saved

    def test_corrupt_queue_blocks_new_claims(self):
        saved = qm.QUEUE_DIR, qm.ARCHIVE_DIR, qm.REGISTRY_FILE
        try:
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                qm.QUEUE_DIR, qm.ARCHIVE_DIR, qm.REGISTRY_FILE = root/"tasks", root/"archive", root/"agents.json"
                qm.QUEUE_DIR.mkdir()
                qm.REGISTRY_FILE.write_text(json.dumps({"agents":[{"id":"chatgpt","status":"active"}]}))
                (qm.QUEUE_DIR/"task-corrupt.json").write_text("{broken")
                with self.assertRaisesRegex(RuntimeError, "Cannot safely read"):
                    qm.create_task("chatgpt", ["CX5"], ["fluids"])
        finally:
            qm.QUEUE_DIR, qm.ARCHIVE_DIR, qm.REGISTRY_FILE = saved


class EvidenceReplayTests(unittest.TestCase):
    def setUp(self):
        self.record = {"status":"verified","agent_id":"reviewer","task_id":"old","evidence_refs":["https://example.com/A"],
                       "conflict_flag":False,"notes":"Retain reviewed provenance."}
        self.ledger = {"records":[{"canonical_model_id":"CX5","slices":{"fluids":self.record}}]}

    def submission(self, refs):
        return {"agent_id":"another","task_id":"new","records":[{"canonical_model_id":"CX5","slice":"fluids","evidence_refs":refs}]}

    def test_verified_replay_does_not_downgrade_or_reassign(self):
        before = copy.deepcopy(self.ledger)
        out, conflicts, _ = apply_submission(self.ledger, self.submission(["https://example.com/A"]))
        self.assertFalse(conflicts)
        self.assertEqual(before, out)

    def test_conflict_replay_cannot_clear_flag(self):
        _, conflicts, _ = apply_submission(self.ledger, self.submission(["https://example.com/a"]))
        self.assertTrue(conflicts)
        self.assertTrue(self.record["conflict_flag"])
        self.assertIn("Retain reviewed provenance.", self.record["notes"])
        before = copy.deepcopy(self.ledger)
        out, conflicts, _ = apply_submission(self.ledger, self.submission(["https://example.com/A"]))
        self.assertTrue(conflicts)
        self.assertEqual(before, out)

    def test_partial_evidence_is_not_overwritten(self):
        self.record["status"] = "in_progress"
        _, conflicts, applied = apply_submission(self.ledger, self.submission(["https://example.com/B"]))
        self.assertTrue(conflicts)
        self.assertFalse(applied)
        self.assertEqual(self.record["evidence_refs"], ["https://example.com/A"])
        self.assertEqual(self.record["status"], "in_progress")
        self.assertTrue(self.record["conflict_flag"])

    def test_empty_evidence_rejected(self):
        before = copy.deepcopy(self.ledger)
        out, conflicts, _ = apply_submission(self.ledger, self.submission([]))
        self.assertTrue(conflicts)
        self.assertEqual(before, out)


if __name__ == "__main__":
    unittest.main()
