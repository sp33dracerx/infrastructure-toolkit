import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from modbus_map import validate


def point(**changes):
    result = dict(id="temperature", device="synthetic_pump", table="input",
                  address=0, type="s16", word_order="single", scale=0.1,
                  offset=0, unit="degC")
    result.update(changes)
    return result


class MapTests(unittest.TestCase):
    def test_widths_boundaries_and_metadata(self):
        for kind, width in (("u16", 1), ("s16", 1), ("u32", 2), ("s32", 2), ("f32", 2)):
            with self.subTest(kind=kind):
                row = validate({"points": [point(type=kind, address=65536-width,
                       word_order="single" if width == 1 else "big")]})["points"][0]
                self.assertEqual(row["end_address"], 65535)
                self.assertEqual(row["width_registers"], width)
                self.assertEqual(row["scale"], 0.1)
                self.assertEqual(row["read_function"], 4)

    def test_overlap_and_adjacent_intervals(self):
        a = point(id="a", type="u32", word_order="little", address=10)
        for address in (9, 10, 11):
            with self.subTest(address=address), self.assertRaises(ValueError):
                validate({"points": [a, point(id="b", address=address,
                          type="u32", word_order="big")]})
        rows = validate({"points": [a, point(id="b", address=12)]})["points"]
        self.assertEqual([r["address"] for r in rows], [10, 12])

    def test_device_and_table_are_separate_namespaces(self):
        result = validate({"points": [point(), point(id="b", table="holding"),
                                     point(id="c", device="other")]})
        self.assertEqual(len(result["points"]), 3)
        self.assertFalse(result["device_access"])
        self.assertFalse(result["mapping_verified"])
        self.assertEqual(result["points"][0]["read_function"], 4)
        self.assertEqual(result["points"][1]["read_function"], 3)

    def test_bad_addresses_and_span_overflow(self):
        for address in (-1, 65536, True, 0.0, "40001", None):
            with self.subTest(address=address), self.assertRaises(ValueError):
                validate({"points": [point(address=address)]})
        with self.assertRaises(ValueError):
            validate({"points": [point(type="u32", word_order="big", address=65535)]})
        # Numeric 40001 is a literal PDU offset, never translated as a reference label.
        self.assertEqual(validate({"points": [point(address=40001)]})["points"][0]["address"], 40001)

    def test_bad_metadata_fails_explicitly(self):
        cases = [("type", []), ("type", "bool"), ("word_order", "little"),
                 ("table", {}), ("table", "coil"), ("id", "bad id"),
                 ("device", ""), ("scale", 0), ("scale", True),
                 ("scale", float("nan")), ("offset", float("inf")),
                 ("offset", 10**400), ("unit", ""), ("unit", " C"),
                 ("unit", "a\nb"), ("unit", "x"*65)]
        for field, value in cases:
            with self.subTest(field=field, value=str(value)[:40]), self.assertRaises(ValueError):
                validate({"points": [point(**{field: value})]})
        with self.assertRaises(ValueError):
            validate({"points": [point(type="f32", word_order="single")]})
        self.assertEqual(validate({"points": [point(scale=-1, offset=2)]})["points"][0]["scale"], -1)

    def test_schema_duplicates_and_bounds(self):
        for plan in (None, [], {}, {"points": []}, {"points": {}},
                     {"points": [point(), point()]}, {"points": [None]},
                     {"points": [point(extra=1)]}, {"points": [point()]*10001}):
            with self.subTest(plan=str(plan)[:80]), self.assertRaises(ValueError):
                validate(plan)
        missing = point()
        del missing["unit"]
        with self.assertRaises(ValueError):
            validate({"points": [missing]})

    def test_determinism_and_input_immutability(self):
        plan = {"points": [point(id="b", address=2), point(id="a")]}
        original = copy.deepcopy(plan)
        report = validate(plan)
        self.assertEqual(report, validate({"points": list(reversed(plan["points"]))}))
        self.assertEqual(plan, original)
        report["points"][0]["unit"] = "changed"
        self.assertEqual(plan, original)

    def test_cli_success_and_rejections(self):
        script = Path(__file__).resolve().parents[1] / "modbus_map.py"
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "map.json"
            for raw, code in ((json.dumps({"points": [point()]}), 0),
                              ('{"points":[],"points":[]}', 2),
                              ('{"points":[', 2),
                              (json.dumps({"points": [point(scale=float("nan"))]}), 2),
                              (" " * (4*1024*1024+1), 2)):
                path.write_text(raw, encoding="utf-8")
                run = subprocess.run([sys.executable, str(script), str(path)],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, code, run.stderr)
                if code == 0:
                    self.assertEqual(json.loads(run.stdout)["points"][0]["end_address"], 0)
                else:
                    self.assertEqual(run.stdout, "")
                    self.assertIn("error:", run.stderr)


if __name__ == "__main__":
    unittest.main()
