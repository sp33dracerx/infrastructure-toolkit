import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from modbus_decode import decode


def document(kind="u16", words=None, order=None, **changes):
    p = dict(id="synthetic", device="lab", table="input", address=0, type=kind,
             word_order=order or ("single" if kind.endswith("16") else "big"),
             scale=1, offset=0, unit="1")
    p.update(changes)
    return {"map": {"points": [p]}, "samples": [{"id": "synthetic", "words": [0] if words is None else words}]}


class DecodeTests(unittest.TestCase):
    def test_signed_unsigned_reference_vectors(self):
        cases = [("u16", [65535], 65535), ("s16", [65535], -1),
                 ("s16", [32768], -32768), ("u32", [4660, 22136], 305419896),
                 ("s32", [65535, 65534], -2), ("s32", [32768, 0], -2147483648)]
        for kind, words, expected in cases:
            with self.subTest(kind=kind, words=words):
                self.assertEqual(decode(document(kind, words))["points"][0]["raw_value"], expected)

    def test_word_order_is_not_byte_order(self):
        self.assertEqual(decode(document("u32", [22136, 4660], "little"))["points"][0]["value"], 305419896)
        self.assertEqual(decode(document("u16", [4660]))["points"][0]["value"], 4660)

    def test_binary32_and_affine_values(self):
        for words, order in (([16256, 0], "big"), ([0, 16256], "little")):
            row = decode(document("f32", words, order, scale=-2, offset=10, unit="degC"))["points"][0]
            self.assertEqual((row["raw_value"], row["value"], row["unit"]), (1.0, 8.0, "degC"))
        self.assertEqual(decode(document("s16", [65526], scale=0.1))["points"][0]["value"], -1)

    def test_nonfinite_and_overflow_rejected(self):
        for words in ([32640, 0], [65408, 0], [32704, 1]):
            with self.subTest(words=words), self.assertRaises(ValueError):
                decode(document("f32", words))
        with self.assertRaises(ValueError):
            decode(document("u32", [65535, 65535], scale=1e308))

    def test_missing_duplicate_unknown_and_bad_words(self):
        for samples in ([], [{"id": "unknown", "words": [0]}],
                        [{"id": "synthetic", "words": [0]}]*2,
                        [{"id": "synthetic", "words": w} for w in []]):
            with self.assertRaises(ValueError):
                d = document(); d["samples"] = samples; decode(d)
        for words in ([], [True], [-1], [65536], [1.0], ["1"], [0, 1], None):
            with self.subTest(words=words), self.assertRaises(ValueError):
                d = document(); d["samples"][0]["words"] = words; decode(d)
        d = document(); d["samples"][0]["extra"] = 1
        with self.assertRaises(ValueError): decode(d)

    def test_schema_and_invalid_map(self):
        for d in (None, {}, {"map": {}, "samples": []},
                  {"map": document()["map"], "samples": {}},
                  document(word_order="little")):
            with self.assertRaises(ValueError): decode(d)

    def test_deterministic_immutable_and_unverified(self):
        d = document(); p = dict(d["map"]["points"][0], id="second", address=2)
        d["map"]["points"].insert(0, p)
        d["samples"].append({"id": "second", "words": [42]})
        original = copy.deepcopy(d)
        result = decode(d)
        self.assertEqual([p["value"] for p in result["points"]], [0, 42])
        self.assertFalse(result["device_access"])
        self.assertFalse(result["sample_authenticity_verified"])
        self.assertFalse(result["sample_simultaneity_verified"])
        d["samples"].reverse(); self.assertEqual(decode(d), result)
        d["samples"].reverse(); result["points"][0]["words"][0] = 999
        self.assertEqual(d, original)

    def test_real_cli_success_and_no_partial_errors(self):
        script = Path(__file__).resolve().parents[1] / "modbus_decode.py"
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "sample.json"
            for raw, code in ((json.dumps(document("f32", [16256, 0])), 0),
                              ('{"map":{},"map":{},"samples":[]}', 2),
                              (json.dumps(document("u16", [True])), 2), ("{", 2)):
                path.write_text(raw)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
                self.assertEqual(r.returncode, code, r.stderr)
                if code == 0: self.assertEqual(json.loads(r.stdout)["points"][0]["value"], 1)
                else: self.assertEqual(r.stdout, ""); self.assertIn("error:", r.stderr)


if __name__ == "__main__": unittest.main()
