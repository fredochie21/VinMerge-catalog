"""Regression tests for Honda oil-filter canonical-part referential integrity.

The test deliberately distinguishes a shared OEM part reference from vehicle
fitment. It requires every fitment to point at the canonical product identity
for the referenced OE part, not a model-specific duplicate.
"""
from __future__ import annotations

import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / "enrichment/research/agent-inbox/task-chatgpt-20261213T073000Z-c01313"
FITMENTS = TASK / "part-fitments"
PRODUCTS = TASK / "parts-products"
REFERENCES = TASK / "part-number-references"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class HondaOilFilterReferentialIntegrityTests(unittest.TestCase):
    def test_gg7_l15a_uses_plc004_product_and_reference(self):
        fitment = read_json(FITMENTS / "FIT-HONDA-GG7-OIL-FILTER-15400RTA004.json")
        product = read_json(PRODUCTS / "HONDA_OIL_FILTER_15400PLC004.json")
        reference = read_json(REFERENCES / "REF-HONDA-15400PLC004-OEM-CANDIDATE.json")

        self.assertEqual(fitment["constraints"]["chassis_codes"], ["GG7"])
        self.assertEqual(fitment["constraints"]["engine_codes"], ["L15A"])
        self.assertEqual(fitment["canonical_part_id"], "HONDA_OIL_FILTER_15400PLC004")
        self.assertEqual(product["canonical_part_id"], fitment["canonical_part_id"])
        self.assertEqual(reference["canonical_part_id"], product["canonical_part_id"])
        self.assertEqual(reference["value_normalized"], "15400PLC004")
        self.assertEqual(fitment["status"], "PENDING_REVIEW")

    def test_rta004_shared_product_is_limited_to_documented_applications(self):
        ze2 = read_json(FITMENTS / "FIT-HONDA-ZE2-15400RTA004-CANDIDATE.json")
        gp2 = read_json(FITMENTS / "FIT-HONDA-GP2-OIL-FILTER-15400RTA004.json")
        product = read_json(PRODUCTS / "HONDA_OIL_FILTER_15400RTA004.json")
        reference = read_json(REFERENCES / "REF-HONDA-15400RTA004-OEM-CANDIDATE.json")
        gg7 = read_json(FITMENTS / "FIT-HONDA-GG7-OIL-FILTER-15400RTA004.json")

        shared_id = "HONDA_OIL_FILTER_15400RTA004"
        self.assertEqual(ze2["canonical_part_id"], shared_id)
        self.assertEqual(gp2["canonical_part_id"], shared_id)
        self.assertEqual(product["canonical_part_id"], shared_id)
        self.assertEqual(reference["canonical_part_id"], shared_id)
        self.assertEqual(reference["value_normalized"], "15400RTA004")
        self.assertNotEqual(gg7["canonical_part_id"], shared_id)
        self.assertEqual(gg7["canonical_part_id"], "HONDA_OIL_FILTER_15400PLC004")
        self.assertEqual(gp2["constraints"]["chassis_codes"], ["GP2"])
        self.assertEqual(gp2["constraints"]["engine_codes"], ["LDA-MF6"])
        self.assertEqual(gp2["status"], "PENDING_REVIEW")
        self.assertEqual(ze2["status"], "PENDING_REVIEW")


    def test_bmw_and_honda_fitment_canonical_ids_resolve_to_product_records(self):
        products = {}
        for product_path in PRODUCTS.glob("*.json"):
            product = read_json(product_path)
            products[product["canonical_part_id"]] = product

        audited_vehicles = {"BMW_X1", "BMW_X5", "HONDA_FIT_SHUTTLE", "HONDA_INSIGHT"}
        audited = []
        for fitment_path in FITMENTS.glob("*.json"):
            fitment = read_json(fitment_path)
            if fitment.get("vehicle_ref") in audited_vehicles:
                audited.append(fitment)
                self.assertIn(
                    fitment["canonical_part_id"],
                    products,
                    f"{fitment_path.name} points to missing canonical product",
                )
        self.assertGreaterEqual(len(audited), 20)

    def test_bmw_and_honda_part_number_references_resolve_to_product_records(self):
        products = {
            read_json(p)["canonical_part_id"]
            for p in PRODUCTS.glob("*.json")
        }
        for reference_path in REFERENCES.glob("*.json"):
            reference = read_json(reference_path)
            canonical_id = reference.get("canonical_part_id", "")
            if canonical_id.startswith(("BMW_", "HONDA_")):
                self.assertIn(
                    canonical_id,
                    products,
                    f"{reference_path.name} points to missing canonical product",
                )

    def test_oem_reference_identity_does_not_inherit_model_specific_product_id(self):
        plc = read_json(PRODUCTS / "HONDA_OIL_FILTER_15400PLC004.json")
        rta = read_json(PRODUCTS / "HONDA_OIL_FILTER_15400RTA004.json")
        self.assertNotEqual(plc["canonical_part_id"], rta["canonical_part_id"])
        self.assertIn("15400-PLC-004", plc["descriptions"][0]["text"])
        self.assertIn("15400-RTA-004", rta["descriptions"][0]["text"])


if __name__ == "__main__":
    unittest.main()
