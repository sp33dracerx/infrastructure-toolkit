import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from waste_heat import plan


def scenario():
    return {"intervals": [{"id": "winter", "hours": 1000, "mining_kw": 100, "heat_fraction": .9,
                           "recovery_fraction": .8, "demand_kw": 50, "parasitic_kw": 5}]}


class HeatTests(unittest.TestCase):
    def test_analytical_balance_and_electrical_separation(self):
        totals = plan(scenario())["totals"]
        self.assertEqual(totals, {"mining_kwh": 100000, "parasitic_kwh": 5000, "source_heat_kwh": 90000,
                                  "recoverable_heat_kwh": 72000, "served_heat_kwh": 50000,
                                  "unused_recoverable_kwh": 22000, "unrecovered_source_kwh": 18000,
                                  "unmet_heat_kwh": 0, "total_electric_kwh": 105000})
        self.assertAlmostEqual(totals["source_heat_kwh"], totals["served_heat_kwh"]+totals["unused_recoverable_kwh"]+totals["unrecovered_source_kwh"])

    def test_seasonal_mismatch_never_transfers_heat(self):
        value = scenario()
        value["intervals"][0].update(mining_kw=0, demand_kw=100)
        value["intervals"].append({**scenario()["intervals"][0], "id": "summer", "demand_kw": 0})
        totals = plan(value)["totals"]
        self.assertEqual(totals["served_heat_kwh"], 0)
        self.assertEqual(totals["unmet_heat_kwh"], 100000)
        self.assertEqual(totals["unused_recoverable_kwh"], 72000)
        self.assertEqual(totals["parasitic_kwh"], 10000)

    def test_fraction_endpoints_zero_and_unmet_demand(self):
        for fraction in (0, 1):
            value = scenario()
            value["intervals"][0].update(heat_fraction=fraction, recovery_fraction=1, demand_kw=200)
            totals = plan(value)["totals"]
            self.assertEqual(totals["served_heat_kwh"], fraction*100000)
            self.assertEqual(totals["unmet_heat_kwh"], 200000-fraction*100000)

    def test_input_immutable_and_no_validation_claims(self):
        value = scenario()
        original = copy.deepcopy(value)
        result = plan(value)
        self.assertEqual(value, original)
        for key in ("temperature_suitability_verified", "equipment_access", "heat_storage_modeled", "savings_verified"):
            self.assertFalse(result[key])

    def test_invalid_schema_bounds_and_numbers(self):
        for bad in (None, [], {}, {"intervals": []}, {"intervals": [None]}):
            with self.assertRaises(ValueError): plan(bad)
        for key, bad in (("hours", 0), ("hours", 8785), ("id", ""), ("heat_fraction", 1.01), ("recovery_fraction", -1),
                         ("mining_kw", True), ("demand_kw", float("nan")), ("parasitic_kw", "5"), ("hours", float("inf"))):
            value = scenario()
            value["intervals"][0][key] = bad
            with self.subTest(key=key, bad=bad), self.assertRaises(ValueError): plan(value)
        value = scenario()
        value["intervals"] *= 2
        with self.assertRaises(ValueError): plan(value)

    def test_numerical_overflow_and_aggregate_limits(self):
        value = scenario()
        value["intervals"][0]["mining_kw"] = 1e308
        with self.assertRaises(ValueError): plan(value)
        value = scenario()
        value["intervals"] = [{**value["intervals"][0], "id": str(i), "hours": 1, "mining_kw": 7e307} for i in range(3)]
        with self.assertRaises(ValueError): plan(value)
        value = scenario()
        value["intervals"] = [{**value["intervals"][0], "id": str(i), "hours": 5000} for i in range(2)]
        with self.assertRaises(ValueError): plan(value)

    def test_real_cli_success_and_rejection(self):
        script = Path(__file__).resolve().parents[1] / "waste_heat.py"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            for raw, code in ((json.dumps(scenario()).encode(), 0), (b'{"intervals":[],"intervals":[]}', 2), (b'\xff', 2), (b' '*(4*1024*1024+1), 2)):
                path.write_bytes(raw)
                result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr)
                if code: self.assertEqual(result.stdout, b'')
                else: self.assertEqual(json.loads(result.stdout), plan(scenario()))
