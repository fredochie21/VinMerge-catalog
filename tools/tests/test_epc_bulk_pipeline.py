import json, tempfile, unittest
from pathlib import Path
from epc_bulk_pipeline import build_report, load_records, classify_scope, record_key

class PipelineTests(unittest.TestCase):
    def test_preserves_original_id_and_payload(self):
        r={"record_id":"OEM-001","part_number":"123-ABC","evidence":[{"url":"https://example.test"}],"configuration_scope":"factory"}
        report=build_report({"id:OEM-001":{"record":r,"sources":["a.json"],"locators":["$.records[0]"],"evidence":r["evidence"]}},[],["a.json"])
        self.assertEqual(report["records"][0]["record"]["record_id"],"OEM-001")
        self.assertEqual(report["records"][0]["record"]["part_number"],"123-ABC")
        self.assertFalse(report["records"][0]["production_eligible"])
    def test_exact_vin_and_configuration_are_separate(self):
        self.assertEqual(classify_scope({"exact_vin_verified":True}),"EXACT_VIN_VERIFIED")
        self.assertEqual(classify_scope({"scope_level":"DOCUMENTED_CONFIGURATION"}),"CONFIGURATION_LEVEL_CANDIDATE")
        self.assertEqual(classify_scope({}),"UNRESOLVED_SCOPE")
    def test_deduplicates_same_identity_and_keeps_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            a={"record_id":"R1","part_number":"P1","evidence":[{"ref":"A"}]}
            b={"record_id":"R1","part_number":"P1","evidence":[{"ref":"B"}]}
            Path(d,"a.json").write_text(json.dumps({"records":[a]}))
            Path(d,"b.json").write_text(json.dumps({"records":[b]}))
            records,_,files=load_records([d])
            self.assertEqual(len(records),1)
            report=build_report(records,[],files)
            self.assertEqual(len(report["records"][0]["evidence_union"]),2)
            self.assertEqual(report["counts"]["duplicate_occurrences"],1)
    def test_missing_assets_are_reported(self):
        r={"record_id":"R2","part_number":"P2","component_system":"brakes"}
        report=build_report({"id:R2":{"record":r,"sources":["x"],"locators":["$"],"evidence":[]}},[],[])
        self.assertEqual(len(report["asset_gaps"]["exact_sku_images"]),1)
        self.assertEqual(len(report["asset_gaps"]["exploded_diagrams"]),1)
    def test_conflicting_same_id_retains_variant(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d,"a.json").write_text(json.dumps({"records":[{"record_id":"R3","part_number":"P3"}]}))
            Path(d,"b.json").write_text(json.dumps({"records":[{"record_id":"R3","part_number":"P4"}]}))
            records,_,_=load_records([d])
            self.assertEqual(len(records["id:R3"]["variants"]),1)

if __name__=="__main__": unittest.main()
