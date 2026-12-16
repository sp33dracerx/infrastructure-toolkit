import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from cgminer_devs import normalize


def response():
    return {"id": 1, "STATUS": [{"STATUS": "S", "Code": 9, "When": 1800000000}],
            "DEVS": [{"ASC": 0, "Status": "Alive", "Enabled": "Y", "MHS av": 1.25, "Temperature": 0}]}


class DeviceTests(unittest.TestCase):
    def test_units_raw_zero_and_unknown_power(self):
        row = normalize(response())["devices"][0]
        self.assertEqual(row["hashrate_average_hps"], 1250000)
        self.assertEqual(row["temperature_reported"], 0)
        self.assertIsNone(row["temperature_unit"])
        self.assertIsNone(row["power_w"])
        self.assertFalse(row["temperature_semantics_verified"])

    def test_scoped_identity_sorting_immutability_and_missing_temperature(self):
        value = response()
        value["DEVS"].append({"PGA": 0, "Status": "Dead", "Enabled": "N", "MHS av": 0, "ID": 0, "Name": "synthetic"})
        value["DEVS"].reverse()
        original = copy.deepcopy(value)
        rows = normalize(value)["devices"]
        self.assertEqual([r["kind"] for r in rows], ["ASC", "PGA"])
        self.assertFalse(rows[1]["reported_enabled"])
        self.assertIsNone(rows[1]["temperature_reported"])
        self.assertEqual(value, original)

    def test_labels_preserved_without_health_inference(self):
        for state in ("Alive", "Sick", "Dead", "NoStart", "Initialising", "Unknown"):
            value = response()
            value["DEVS"][0]["Status"] = state
            self.assertEqual(normalize(value)["devices"][0]["reported_status"], state)
            self.assertNotIn("healthy", normalize(value))

    def test_invalid_identity_labels_numbers_and_ambiguity(self):
        for key, bads in {"ASC": [True, -1, 2**31, "0"], "Status": [None, [], "healthy"],
                          "Enabled": [True, None, "yes"], "MHS av": [None, True, -1, float("nan"), 1e308, 10**400],
                          "Temperature": [True, "50", float("inf"), 10**400]}.items():
            for bad in bads:
                value = response()
                value["DEVS"][0][key] = bad
                with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                    normalize(value)
        for extra in ({"PGA": 0}, {"GPU": 0}, {"GHS av": 1}):
            value = response()
            value["DEVS"][0].update(extra)
            with self.assertRaises(ValueError):
                normalize(value)

    def test_response_bounds_duplicates_and_command_status(self):
        for value in (None, [], {}, {**response(), "id": 0}, {**response(), "id": True}):
            with self.assertRaises(ValueError): normalize(value)
        for devices in ([], [None], response()["DEVS"] * 2, response()["DEVS"] * 4097):
            with self.assertRaises(ValueError): normalize({**response(), "DEVS": devices})
        for status in ([], [{"STATUS": "E", "Code": 9}], [{"STATUS": "S", "Code": True}], [{"STATUS": "S", "Code": 11}]):
            with self.assertRaises(ValueError): normalize({**response(), "STATUS": status})

    def test_real_cli_and_no_partial_json(self):
        script = Path(__file__).resolve().parents[1] / "cgminer_devs.py"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            for raw, code in ((json.dumps(response()).encode(), 0), (b'{"id":1,"id":1}', 2), (b'\xff', 2), (b' '*(4*1024*1024+1), 2)):
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                if code: self.assertEqual(result.stdout, b'')
                else: self.assertEqual(json.loads(result.stdout), normalize(response()))
