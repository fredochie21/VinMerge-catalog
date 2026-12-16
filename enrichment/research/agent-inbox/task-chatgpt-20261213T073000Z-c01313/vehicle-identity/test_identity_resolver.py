import unittest
from identity_resolver import resolve_identifier, normalize_identifier


class VehicleIdentityResolverTests(unittest.TestCase):
    def test_bmw_x1_type_code_generalizes_to_genuine_unseen_vins(self):
        for vin in ("WBAVL32020VN78595", "WBAVL320X0VL04285", "WBAVL32060VP94868"):
            with self.subTest(vin=vin):
                result = resolve_identifier(vin)
                self.assertEqual(result["canonical_model_id"], "BMW_X1")
                self.assertEqual(result["type_code"], "VL32")
                self.assertEqual(result["profile"]["engine"]["code"], "N46N")
                self.assertFalse(result["exact_build_resolved"])

    def test_bmw_x5_fe82_generalizes_to_adjacent_genuine_vin(self):
        for vin in ("WBAFE82080LJ52269", "WBAFE82020LJ52249"):
            result = resolve_identifier(vin)
            self.assertEqual(result["canonical_model_id"], "BMW_X5")
            self.assertEqual(result["type_code"], "FE82")
            self.assertEqual(result["profile"]["engine"]["code"], "N62N")
            self.assertEqual(result["profile"]["non_equivalent_engine_candidate"]["code"], "N62B48B")
            self.assertEqual(result["profile"]["non_equivalent_engine_candidate"]["status"], "NOT_EQUIVALENT_UNPROVEN")
            self.assertFalse(result["exact_build_resolved"])

    def test_mercedes_w203_type_code_not_exact_vin_allowlist(self):
        for vin in ("WDC2030462R214232", "WDC2030462R241396", "WDC2030462R217132"):
            result = resolve_identifier(vin)
            self.assertEqual(result["type_code"], "203.046")
            self.assertEqual(result["profile"]["engine"]["code"], "M271.946")

    def test_mercedes_w204_type_code(self):
        result = resolve_identifier("WDD2042522F157989")
        self.assertEqual(result["type_code"], "204.252")
        self.assertEqual(result["profile"]["engine"]["code"], "M272.921")
        self.assertEqual(result["position_9_value"], "2")
        self.assertEqual(result["manufacturer_descriptor_4_to_9"], "204252")
        self.assertNotIn("check_digit", result)
        self.assertNotIn("model_year_code", result)
        self.assertIn("market badge", " ".join(result["profile"]["exact_build"]["unresolved"]))

    def test_mercedes_w166_type_code_and_conflict_are_preserved(self):
        for vin in ("WDC1660752A848050", "WDC1660752A855193"):
            result = resolve_identifier(vin)
            self.assertEqual(result["type_code"], "166.075")
            self.assertEqual(result["profile"]["engine"]["code"], "M157.982")
            self.assertEqual(result["profile"]["conflict"]["status"], "SECONDARY_SOURCE_CONFLICT")

    def test_land_rover_vds_descriptor_extracts_engine_year_and_steering(self):
        result = resolve_identifier("SALRA2AKXHA011263")
        self.assertEqual(result["canonical_model_id"], "LAND_ROVER_DISCOVERY")
        self.assertEqual(result["engine_candidate"], "306DT 3.0L V6 turbo-diesel")
        self.assertEqual(result["model_year"], 2017)
        self.assertEqual(result["steering_transmission_candidate"], "RHD automatic")
        self.assertFalse(result["exact_build_resolved"])

    def test_land_rover_related_unseen_vins_use_family_descriptor(self):
        for vin in ("SALRA2AKXKA090313", "SALRA2BK1JA064003"):
            result = resolve_identifier(vin)
            self.assertEqual(result["canonical_model_id"], "LAND_ROVER_DISCOVERY")
            self.assertEqual(result["identity_level"], "VIN_DESCRIPTOR")

    def test_gp2_hyphen_space_and_compact_forms_normalize(self):
        values = ("GP2-3121143", "gp2 3121143", "GP23121143")
        results = [resolve_identifier(x) for x in values]
        self.assertEqual({r["normalized"] for r in results}, {"GP23121143"})
        self.assertTrue(all(r["canonical_model_id"] == "HONDA_FIT_SHUTTLE" for r in results))
        self.assertTrue(all(r["status"] == "FRAME_RANGE_CONFIRMED" for r in results))

    def test_gp2_published_range_boundaries(self):
        for frame in ("GP2-3100001", "GP2-3123972"):
            self.assertEqual(resolve_identifier(frame)["status"], "FRAME_RANGE_CONFIRMED")

    def test_nt32_remains_distinct_from_hnt32_hybrid(self):
        for frame in ("NT32-510858", "NT32-533100", "nt32 510858"):
            result = resolve_identifier(frame)
            self.assertEqual(result["canonical_model_id"], "NISSAN_X_TRAIL")
            self.assertEqual(result["profile"]["engine"]["code"], "MR20DD")
            self.assertEqual(result["model_year"], 2015)
        hybrid = resolve_identifier("HNT32-510858")
        self.assertEqual(hybrid["status"], "DISTINCT_PREFIX_NOT_ALIAS")
        self.assertIsNone(hybrid.get("canonical_model_id"))

    def test_fja300_remains_distinct_from_vja300(self):
        result = resolve_identifier("FJA300-4057096")
        self.assertEqual(result["canonical_model_id"], "TOYOTA_LAND_CRUISER")
        self.assertEqual(result["profile"]["engine"]["code"], "F33A-FTV")
        conflict = resolve_identifier("VJA300-4057096")
        self.assertEqual(conflict["status"], "DISTINCT_PREFIX_NOT_ALIAS")

    def test_subaru_sh5_returns_family_not_single_grade(self):
        for frame in ("SH5", "SH5-016121", "sh5 016121"):
            result = resolve_identifier(frame)
            self.assertEqual(result["canonical_model_id"], "SUBARU_FORESTER")
            self.assertEqual(result["status"], "FAMILY_ONLY" if frame == "SH5" else "CHASSIS_FAMILY_SUPPORTED_BUILD_PENDING")
            self.assertIsNone(result["profile"]["engine"]["code"])
            self.assertFalse(result["exact_build_resolved"])

    def test_normalization_does_not_accept_arbitrary_punctuation(self):
        self.assertEqual(normalize_identifier(" gp2 - 3121143 "), "GP23121143")
        self.assertEqual(resolve_identifier("GP2/3121143")["status"], "INVALID")

    def test_invalid_standard_vins_fail_closed(self):
        for vin in ("WBAVL32020VN7859", "WBAVL32020VN785950", "WBAIL32020VN78595", "WBAOL32020VN78595", "WBAQL32020VN78595"):
            with self.subTest(vin=vin):
                self.assertEqual(resolve_identifier(vin)["status"], "INVALID")

    def test_invalid_or_unknown_jdm_identifiers_fail_closed(self):
        for frame in ("NT32-ABCDEF", "GP2-123", "XYZ-123456", "HNT32-510858"):
            with self.subTest(frame=frame):
                self.assertIsNone(resolve_identifier(frame).get("canonical_model_id"))

    def test_unknown_valid_standard_vin_does_not_fall_back_to_make_only(self):
        result = resolve_identifier("WBA00000000000000")
        self.assertEqual(result["status"], "UNRESOLVED_STANDARD_VIN")
        self.assertNotIn("canonical_model_id", result)

    def test_machine_readable_records_have_unique_ids_and_valid_evidence(self):
        from identity_resolver import _DATA
        source_ids = [item["id"] for item in _DATA["sources"]]
        self.assertEqual(len(source_ids), len(set(source_ids)))
        known_sources = set(source_ids)
        profile_ids = [item["profile_id"] for item in _DATA["profiles"]]
        self.assertEqual(len(profile_ids), len(set(profile_ids)))
        known_profiles = set(profile_ids)
        for group in ("vin_type_code_rules", "vin_descriptor_rules", "jdm_chassis_rules"):
            for rule in _DATA[group]:
                self.assertIn(rule["profile_id"], known_profiles)
                self.assertTrue(set(rule["source_refs"]).issubset(known_sources))
        for profile in _DATA["profiles"]:
            self.assertTrue(set(profile["source_refs"]).issubset(known_sources))
            self.assertFalse(profile["exact_build"]["resolved"])


if __name__ == "__main__":
    unittest.main()
