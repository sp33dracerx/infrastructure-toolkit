import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from cgminer_summary import normalize


def response():
    return {"STATUS": [{"STATUS": "S", "Code": 11, "When": 1800000000}],
            "SUMMARY": [{"Elapsed": 3600, "MHS av": 1250000.25,
                         "Accepted": 123, "Rejected": 4}], "id": 1}


class SummaryTests(unittest.TestCase):
    def test_units_counters_and_missing_measurements(self):
        result = normalize(response())
        self.assertEqual(result["hashrate_average_hps"], 1250000250000.0)
        self.assertEqual(result["uptime_seconds"], 3600)
        self.assertEqual((result["accepted_shares"], result["rejected_shares"]), (123, 4))
        self.assertEqual(result["source_request_time_unix_seconds"], 1800000000)
        for name in ("power_w", "temperature_c", "measurement_time"):
            self.assertIsNone(result[name])
        for name in ("device_access", "freshness_verified", "authenticity_verified"):
            self.assertIs(result[name], False)

    def test_zero_and_counter_boundaries(self):
        item = response()
        item["SUMMARY"][0].update({"Elapsed": 0, "MHS av": 0, "Accepted": 2**63-1, "Rejected": 0})
        self.assertEqual(normalize(item)["hashrate_average_hps"], 0)
        self.assertEqual(normalize(item)["accepted_shares"], 2**63-1)

    def test_unknown_fields_ignored_without_input_mutation(self):
        item = response()
        item["STATUS"][0]["Description"] = "synthetic description"
        item["SUMMARY"][0].update({"Power": 1000, "Temperature": 50, "MHS 5s": 1})
        original = copy.deepcopy(item)
        result = normalize(item)
        self.assertEqual(item, original)
        self.assertEqual(result, normalize(item))
        self.assertNotIn("Description", result)
        self.assertIsNone(result["power_w"])
        self.assertEqual(result["hashrate_average_hps"], 1250000250000.0)

    def test_response_shape_and_truncation(self):
        for item in ([], None, {}, {"id": 0}, {"id": True}):
            with self.subTest(item=item), self.assertRaises(ValueError):
                normalize(item)
        for key in ("STATUS", "SUMMARY"):
            for value in (None, {}, [], [1], [{}, {}]):
                item = response()
                item[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    normalize(item)

    def test_status_must_be_successful_summary(self):
        for key, values in (("STATUS", ["W", "I", "E", "F", None, 1]),
                            ("Code", [True, 11.0, "11", 0, None]),
                            ("When", [True, -1, 1.0, "1", None, 2**63])):
            for value in values:
                item = response()
                item["STATUS"][0][key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    normalize(item)

    def test_missing_or_invalid_summary_fields(self):
        for key in ("Elapsed", "Accepted", "Rejected", "MHS av"):
            item = response()
            del item["SUMMARY"][0][key]
            with self.subTest(missing=key), self.assertRaises(ValueError):
                normalize(item)
        for key in ("Elapsed", "Accepted", "Rejected"):
            for value in (True, -1, 1.5, "1", None, 2**63):
                item = response()
                item["SUMMARY"][0][key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    normalize(item)
        item = response()
        item["SUMMARY"][0]["Elapsed"] = 2**53
        with self.assertRaises(ValueError):
            normalize(item)

    def test_nonfinite_negative_or_overflow_rate(self):
        for value in (True, None, "1", -0.01, float("nan"), float("inf"), 1e308, 10**400):
            item = response()
            item["SUMMARY"][0]["MHS av"] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize(item)

    def test_ghs_dialect_never_silently_treated_as_mhs(self):
        for keep_mhs in (True, False):
            item = response()
            item["SUMMARY"][0]["GHS av"] = 1250
            if not keep_mhs:
                del item["SUMMARY"][0]["MHS av"]
            with self.assertRaises(ValueError):
                normalize(item)

    def test_actual_cli_success_and_rejection_without_partial_output(self):
        script = pathlib.Path(__file__).resolve().parents[1] / "cgminer_summary.py"
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "response.json"
            def run(raw):
                path.write_bytes(raw)
                return subprocess.run([sys.executable, str(script), str(path)], capture_output=True)
            result = run(json.dumps(response()).encode())
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), normalize(response()))
            for raw in (b'{"id":1,"id":1}', b'{', b'\xff',
                        b' ' * (4*1024*1024 + 1),
                        json.dumps({**response(), "id": 0}).encode()):
                result = run(raw)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, b'')
                self.assertIn(b'error:', result.stderr)


if __name__ == "__main__":
    unittest.main()
