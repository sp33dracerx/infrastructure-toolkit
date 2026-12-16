import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import relay_timeline as rt

STAMP = "2026-01-01T00:00:00Z"


def document(rows):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(rt.HEADER)
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


class TimelineTests(unittest.TestCase):
    def test_chronological_order_and_exact_offsets(self):
        raw = document([("r2", "OPEN", "2026-01-01T00:00:00.000002Z"),
                        ("r1", "PICKUP", "2025-12-31T23:59:59.999999+00:00")])
        result = rt.normalize(raw)
        self.assertEqual([r["input_record"] for r in result["records"]], [2, 1])
        self.assertEqual([r["offset_microseconds"] for r in result["records"]], [0, 3])
        self.assertEqual(result["input_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertFalse(result["causal_order_verified"])
        self.assertFalse(result["timestamps_verified"])
        self.assertFalse(result["source_identity_verified"])
        self.assertFalse(result["device_access"])

    def test_ties_use_source_event_then_input_record(self):
        result = rt.normalize(document([("z", "A", STAMP), ("a", "Z", STAMP),
                                        ("a", "A", STAMP), ("a", "A", STAMP)]))
        self.assertEqual([r["input_record"] for r in result["records"]], [3, 4, 2, 1])
        self.assertEqual(result, rt.normalize(document([("z", "A", STAMP), ("a", "Z", STAMP),
                                                       ("a", "A", STAMP), ("a", "A", STAMP)])))

    def test_duplicates_retain_all_and_first_input_reference(self):
        result = rt.normalize(document([("r", "OPEN", STAMP),
                                        ("r", "OPEN", "2026-01-01T00:00:00.000000+00:00"),
                                        ("s", "OPEN", STAMP), ("r", "CLOSE", STAMP),
                                        ("r", "OPEN", STAMP)]))
        self.assertEqual(result["record_count"], 5)
        self.assertEqual(result["duplicate_count"], 2)
        self.assertEqual({r["input_record"]: r["duplicate_of"] for r in result["records"]},
                         {1: None, 2: 1, 3: None, 4: None, 5: 1})
        self.assertEqual(result["records"][1]["input_timestamp"], STAMP)

    def test_csv_quotes_commas_and_line_endings(self):
        raw = document([("relay_1", 'Input "A", asserted', STAMP)])
        self.assertEqual(rt.normalize(raw)["records"][0]["event"], 'Input "A", asserted')
        self.assertEqual(rt.normalize(raw.replace(b"\r\n", b"\n"))["record_count"], 1)

    def test_reject_header_shape_and_empty_records(self):
        for raw in (b"", b"source,event,timestamp\n", b"event,source,timestamp\n",
                    b"source,event,timestamp,extra\n", b"source,source,timestamp\n",
                    b"\xef\xbb\xbfsource,event,timestamp\n", b"source,event,timestamp\n\n",
                    document([("r", "OPEN")]), document([("r", "OPEN", STAMP, "extra")])):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                rt.normalize(raw)

    def test_reject_bad_timestamp_syntax_and_calendar(self):
        for stamp in ("2026-01-01", "2026-01-01T00:00:00", "2026-01-01 00:00:00Z",
                      "2026-01-01T00:00:00-00:00", "2026-01-01T00:00:00+01:00",
                      "2026-01-01T00:00:00.0000001Z", "2026-02-29T00:00:00Z",
                      "2026-01-01T00:00:60Z", "0000-01-01T00:00:00Z", STAMP + " "):
            with self.subTest(stamp=stamp), self.assertRaises(ValueError):
                rt.normalize(document([("r", "OPEN", stamp)]))

    def test_reject_source_and_event_contract(self):
        for source in ("", " r", "a/b", "a" * 65, "\u03b1"):
            with self.subTest(source=source), self.assertRaises(ValueError):
                rt.normalize(document([(source, "OPEN", STAMP)]))
        for event in ("", "  ", "a" * 257, "a\nb", "a\tb", "\x00", "\x7f", "\u03b1"):
            with self.subTest(event=event), self.assertRaises(ValueError):
                rt.normalize(document([("r", event, STAMP)]))
        self.assertEqual(rt.normalize(document([("r" * 64, "e" * 256, STAMP)]))["record_count"], 1)

    def test_malformed_csv_and_invalid_utf8(self):
        for raw in (b'source,event,timestamp\nr,"unterminated',
                    b'source,event,timestamp\nr,"a"x,b\n', b"\xff"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                rt.normalize(raw)

    def test_input_and_record_budgets(self):
        with self.assertRaises(ValueError):
            rt.normalize("not bytes")
        with self.assertRaises(ValueError):
            rt.normalize(b"x" * (rt.MAX_INPUT_BYTES + 1))
        with patch.object(rt, "MAX_RECORDS", 2):
            self.assertEqual(rt.normalize(document([("r", "E", STAMP)] * 2))["record_count"], 2)
            with self.assertRaises(ValueError):
                rt.normalize(document([("r", "E", STAMP)] * 3))

    def test_calendar_extremes_and_leap_day(self):
        result = rt.normalize(document([("r", "E", "9999-12-31T23:59:59.999999Z"),
                                        ("r", "E", "0001-01-01T00:00:00Z"),
                                        ("r", "E", "2024-02-29T00:00:00.1Z")]))
        self.assertEqual(result["records"][-1]["offset_microseconds"], 315537897599999999)
        self.assertEqual(result["records"][1]["timestamp"], "2024-02-29T00:00:00.100000Z")

    def test_cli_success_immutable_source_and_error_no_partial_output(self):
        script = Path(rt.__file__).resolve()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.csv"
            raw = document([("r", "PICKUP", STAMP), ("r", "OPEN", STAMP)])
            path.write_bytes(raw)
            good = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertEqual(json.loads(good.stdout)["record_count"], 2)
            self.assertEqual(path.read_bytes(), raw)
            for bad in (raw + b"bad,row\n", b"\xff", b"x" * (rt.MAX_INPUT_BYTES + 1)):
                path.write_bytes(bad)
                result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(path.read_bytes(), bad)
            path.unlink()
            missing = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
            self.assertEqual(missing.returncode, 2)
            self.assertEqual(missing.stdout, "")


if __name__ == "__main__":
    unittest.main()
