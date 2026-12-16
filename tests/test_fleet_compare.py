import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fleet_compare import compare


def document():
    row = {"id": "miner_01", "generation": "hardware_1", "counter_epoch": "boot_1", "accepted": 10, "rejected": 2}
    return {"before": {"observed_at": "2026-01-01T00:00:00Z", "devices": [row]},
            "after": {"observed_at": "2026-01-02T00:00:00.000001+00:00", "devices": [{**row, "accepted": 25, "rejected": 3}]}}


class FleetTests(unittest.TestCase):
    def test_exact_interval_deltas_and_no_mutation(self):
        value = document()
        old = copy.deepcopy(value)
        result = compare(value)
        self.assertEqual(result["elapsed_microseconds"], 86400000001)
        self.assertEqual(result["devices"], [{"id": "miner_01", "state": "compared", "accepted_delta": 15, "rejected_delta": 1}])
        self.assertEqual(value, old)
        self.assertFalse(result["counter_continuity_verified"])

    def test_discontinuities_never_produce_deltas(self):
        for key, val, state in (("generation", "hardware_2", "replaced"), ("counter_epoch", "boot_2", "declared_reset"), ("accepted", 0, "counter_decreased"), ("rejected", 0, "counter_decreased")):
            value = document()
            value["after"]["devices"][0][key] = val
            row = compare(value)["devices"][0]
            self.assertEqual(row["state"], state)
            self.assertIsNone(row["accepted_delta"])
            self.assertIsNone(row["rejected_delta"])

    def test_addition_absence_empty_and_deterministic_order(self):
        value = document()
        value["after"]["devices"][0]["id"] = "another"
        rows = compare(value)["devices"]
        self.assertEqual([r["state"] for r in rows], ["added", "absent_after"])
        self.assertTrue(all(r["accepted_delta"] is None for r in rows))
        for v in value.values(): v["devices"] = []
        self.assertEqual(compare(value)["devices"], [])

    def test_zero_delta_and_integer_boundary(self):
        value = document()
        for snapshot in value.values():
            snapshot["devices"][0].update(accepted=2**63-1, rejected=0)
        self.assertEqual(compare(value)["devices"][0]["accepted_delta"], 0)

    def test_timestamp_policy_and_order(self):
        for bad in (None, 123, "2026-01-01", "2026-01-01T00:00:00", "2026-01-01T00:00:00+01:00", "2026-02-30T00:00:00Z", "2026-01-01T00:00:00.1234567Z", "2026-01-01T00:00:60Z"):
            value = document()
            value["after"]["observed_at"] = bad
            with self.subTest(bad=bad), self.assertRaises(ValueError): compare(value)
        for stamp in ("2026-01-01T00:00:00+00:00", "2025-12-31T23:59:59Z"):
            value = document()
            value["after"]["observed_at"] = stamp
            with self.assertRaises(ValueError): compare(value)

    def test_strict_schema_identifiers_counters_and_bounds(self):
        for key, val in (("id", ""), ("id", []), ("generation", "a b"), ("counter_epoch", None), ("accepted", True), ("accepted", -1), ("rejected", 2**63), ("rejected", 1.0)):
            value = document()
            value["after"]["devices"][0][key] = val
            with self.subTest(key=key, val=val), self.assertRaises(ValueError): compare(value)
        for rows in (None, {}, [None], document()["after"]["devices"]*2, document()["after"]["devices"]*4097):
            value = document()
            value["after"]["devices"] = rows
            with self.assertRaises(ValueError): compare(value)
        for value in ([], {}, {**document(), "unknown": 1}):
            with self.assertRaises(ValueError): compare(value)

    def test_real_cli_success_and_invalid_without_partial_output(self):
        script = Path(__file__).resolve().parents[1] / "fleet_compare.py"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "history.json"
            for raw, code in ((json.dumps(document()).encode(), 0), (b'{"before":1,"before":2}', 2), (b'\xff', 2), (b' '*(4*1024*1024+1), 2)):
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                if code: self.assertEqual(result.stdout, b'')
                else: self.assertEqual(json.loads(result.stdout), compare(document()))
