import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from cgminer_devs import normalize
import test_cgminer_devs as fixtures


class CounterTests(unittest.TestCase):
    def test_default_contract_ignores_unselected_counter_extensions(self):
        value = fixtures.response()
        original = normalize(value)
        value["DEVS"][0].update({"Accepted": "bad", "Rejected": -1, "Hardware Errors": None})
        self.assertEqual(normalize(value), original)
        self.assertEqual(normalize(value, include_counters=False), original)
        self.assertNotIn("counters", original["devices"][0])

    def test_zero_upper_bound_and_missing_are_distinct(self):
        value = fixtures.response()
        value["DEVS"][0].update({"Accepted": 0, "Rejected": 2**63 - 1})
        result = normalize(value, include_counters=True)
        self.assertEqual(result["devices"][0]["counters"], {
            "accepted_shares": 0, "rejected_shares": 2**63 - 1,
            "hardware_errors": None, "reset_epoch": None})
        self.assertEqual(result["schema_version"], 1)
        self.assertFalse(result["freshness_verified"])
        self.assertNotIn("error_rate", result["devices"][0])

    def test_strict_option_and_counter_types(self):
        for flag in (None, 0, 1, "yes", [], {}):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                normalize(fixtures.response(), include_counters=flag)
        for field in ("Accepted", "Rejected", "Hardware Errors"):
            for bad in (None, True, False, -1, 1.0, "1", [], {}, 2**63, float("inf")):
                value = fixtures.response()
                value["DEVS"][0][field] = bad
                with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                    normalize(value, include_counters=True)

    def test_counters_stay_with_scoped_devices_without_input_mutation(self):
        value = fixtures.response()
        value["DEVS"][0].update({"Accepted": 3, "Rejected": 1, "Hardware Errors": 7})
        value["DEVS"].insert(0, {"PGA": 0, "Status": "Dead", "Enabled": "N", "MHS av": 0})
        before = copy.deepcopy(value)
        rows = normalize(value, include_counters=True)["devices"]
        self.assertEqual([row["kind"] for row in rows], ["ASC", "PGA"])
        self.assertEqual(rows[0]["counters"]["hardware_errors"], 7)
        self.assertEqual(rows[0]["counters"]["accepted_shares"], 3)
        self.assertIsNone(rows[1]["counters"]["accepted_shares"])
        self.assertIsNone(rows[1]["counters"]["reset_epoch"])
        self.assertEqual(value, before)

    def test_actual_cli_success_rejection_and_source_immutability(self):
        script = Path(__file__).resolve().parents[1] / "cgminer_devs.py"
        value = fixtures.response()
        value["DEVS"][0].update({"Accepted": 5, "Rejected": 0, "Hardware Errors": 2})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            raw = json.dumps(value).encode()
            path.write_bytes(raw)
            for extra in ([], ["--include-counters"]):
                result = subprocess.run([sys.executable, str(script), str(path), *extra], capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), normalize(value, include_counters=bool(extra)))
                self.assertEqual(path.read_bytes(), raw)
            value["DEVS"][0]["Hardware Errors"] = -1
            path.write_text(json.dumps(value))
            result = subprocess.run([sys.executable, str(script), "--include-counters", str(path)], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertIn(b"Hardware Errors", result.stderr)
