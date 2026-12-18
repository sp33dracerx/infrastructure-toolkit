import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from water_balance import simulate, MAX_INPUT_BYTES


class WaterInputTests(unittest.TestCase):
    def run_input(self, raw):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'private-input.json'
            p.write_bytes(raw)
            result = self.run_path(p)
            self.assertEqual(p.read_bytes(), raw)
            return result

    def run_path(self, path):
        return subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] / 'water_balance.py'), str(path)], capture_output=True)

    def reject(self, raw):
        result = self.run_input(raw)
        self.assertEqual((result.returncode, result.stdout, result.stderr), (2, b'', b'error: invalid or unreadable water balance document\n'))

    def fixture(self):
        return dict(capacity_l=100, initial_l=50, pump_l_s=1, intervals=[dict(seconds=10, inflow_l=60, demand_l=30)])

    def test_valid_output_and_source_immutability(self):
        source = self.fixture()
        result = self.run_input(json.dumps(source).encode())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (json.dumps(simulate(source), indent=2, allow_nan=False)+'\n').encode())
        self.assertEqual(result.stderr, b'')

    def test_duplicate_keys_are_private(self):
        for raw in (b'{"private-key":1,"private-key":2}', b'{"intervals":[{"private-key":1,"private-key":2}]}', b'{"pump_l_s":0,"pump_l_\\u0073":1}'):
            with self.subTest(raw=raw):
                self.reject(raw)

    def test_malformed_encoding_json_and_depth(self):
        for raw in (b'\xffprivate-value', b'{"private-value":', b'['*1500+b'0'+b']'*1500):
            with self.subTest(raw=raw[:25]):
                self.reject(raw)

    def test_invalid_schemas_and_numbers(self):
        for raw in (b'null', b'[]', b'{}', b'{"capacity_l":NaN}', json.dumps(dict(self.fixture(), initial_l=-1)).encode(), json.dumps(dict(self.fixture(), pump_l_s=True)).encode()):
            with self.subTest(raw=raw):
                self.reject(raw)

    def test_exact_byte_boundary(self):
        raw = json.dumps(self.fixture()).encode()
        raw += b' '*(MAX_INPUT_BYTES-len(raw))
        self.assertEqual(self.run_input(raw).returncode, 0)
        self.reject(raw+b' ')

    def test_unreadable_paths_are_private(self):
        with tempfile.TemporaryDirectory() as tmp:
            for path in (Path(tmp), Path(tmp)/'private-missing.json'):
                with self.subTest(path=path):
                    r=self.run_path(path)
                    self.assertEqual((r.returncode,r.stdout,r.stderr),(2,b'',b'error: invalid or unreadable water balance document\n'))


if __name__ == '__main__':
    unittest.main()
