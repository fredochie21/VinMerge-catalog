"""Regression tests for the escaped-regex transmission audit defect.

Run: python -m unittest discover -s tests -p 'test_identifier_audit_regex_regression.py' -v
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_identifier_audit_snapshot as audit  # noqa: E402\nimport validate_audit_checkpoint as checkpoint  # noqa: E402


class TransmissionRegexRegressionTests(unittest.TestCase):
    def test_generic_transmission_labels_match_digit_and_nondigit_forms(self):
        for value in ("5MT", "4AT", "7DCT", "AMT", "AT", "MT"):
            with self.subTest(value=value):
                self.assertIsNotNone(audit.GENERIC_TRANSMISSION.fullmatch(value))

    def test_generic_transmission_labels_are_case_insensitive(self):
        for value in ("5mt", "4at", "7dct", "amt"):
            with self.subTest(value=value):
                self.assertIsNotNone(audit.GENERIC_TRANSMISSION.fullmatch(value))

    def test_speed_descriptions_match_escaped_digit_pattern(self):
        for value in ("7-speed", "6-speed MT", "8-speed AT", "9-speed DCT"):
            with self.subTest(value=value):
                self.assertIsNotNone(audit.SPEED_DESCRIPTION.fullmatch(value))

    def test_speed_description_rejects_malformed_values(self):
        for value in ("7speed", "speed-7", "7-speed CVT", "seven-speed"):
            with self.subTest(value=value):
                self.assertIsNone(audit.SPEED_DESCRIPTION.fullmatch(value))

    def test_generic_transmission_rejects_descriptive_non_codes(self):
        for value in ("CVT", "E-CVT", "single-speed", "7-speed"):
            with self.subTest(value=value):
                self.assertIsNone(audit.GENERIC_TRANSMISSION.fullmatch(value))



class AuditCheckpointSchemaRegressionTests(unittest.TestCase):
    def test_wmi_validator_uses_accepted_master_field_name(self):
        self.assertEqual(checkpoint.WMI_FIELD, "manufacturer_wmi_routing")\n        self.assertEqual(checkpoint.FIELD_MAP["wmi"], "manufacturer_wmi_routing")\n        records = checkpoint.extract_records({"master_vehicle_inventory": {"toyota": [{"model_id": "TOYOTA_TEST"}]}})\n        self.assertEqual(records, [{"model_id": "TOYOTA_TEST"}])
        source = (ROOT / "scripts" / "generate_identifier_audit_register.py").read_text(encoding="utf-8")
        self.assertIn('fields.get("manufacturer_wmi_routing", [])', source)

if __name__ == "__main__":
    unittest.main()
