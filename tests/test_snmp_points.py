import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from snmp_points import evaluate


def point(device='a', oid='1.3', unit='declared-unit'):
    return dict(device=device, oid=oid, unit=unit)


class PointsTests(unittest.TestCase):
    def test_numeric_order_and_immutability(self):
        plan = {'points': [point('b'), point(oid='1.3.10'), point(oid='1.3.2')]}
        saved = copy.deepcopy(plan)
        result = evaluate(plan)
        self.assertEqual([p['oid'] for p in result['points']], ['1.3.2', '1.3.10', '1.3'])
        self.assertEqual(result, evaluate({'points': list(reversed(plan['points']))}))
        self.assertEqual(plan, saved)
        self.assertEqual(result['device_count'], 2)
        for name in ['units_verified', 'semantic_validation', 'network_access']:
            self.assertIs(result[name], False)
        result['points'][0]['unit'] = 'changed'
        self.assertEqual(plan, saved)

    def test_scoped_duplicates(self):
        self.assertEqual(evaluate({'points': [point('a'), point('A')]})['device_count'], 2)
        for rows in [[point(), point()], [point(), point(unit='different')]]:
            with self.assertRaises(ValueError):
                evaluate({'points': rows})

    def test_schema_and_label_bounds(self):
        for plan in [None, [], {}, {'points': []}, {'points': [point()], 'extra': 1},
                     {'points': (point(),)}, {'points': [None]},
                     {'points': [dict(point(), extra=1)]}, {'points': [{'device': 'a'}]}]:
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                evaluate(plan)
        for key, values in {'device': ['', 'x'*65, ' a', 'a b', 'é', True],
                            'unit': ['', 'x'*65, ' unit', 'unit ', '\n', 'é', 1]}.items():
            for value in values:
                row = point()
                row[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    evaluate({'points': [row]})
        self.assertEqual(evaluate({'points': [point('x'*64, unit='x'*64)]})['device_count'], 1)

    def test_oid_contract_and_maximum_points(self):
        for oid in ['01.3', '.1.3', '1.40', '2.4294967296', '1.3\n', True, [1, 3]]:
            with self.subTest(oid=oid), self.assertRaises(ValueError):
                evaluate({'points': [point(oid=oid)]})
        largest = '2.' + '.'.join(['4294967295'] * 127)
        self.assertEqual(evaluate({'points': [point(oid=largest)]})['points'][0]['oid'], largest)
        rows = [point(oid='1.3.'+str(i)) for i in range(4096)]
        self.assertEqual(len(evaluate({'points': rows})['points']), 4096)
        with self.assertRaises(ValueError):
            evaluate({'points': rows + [point(oid='1.3.4096')]})

    def test_actual_cli_success_and_immutable_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'input.json'
            raw = json.dumps({'points': [point(oid='2.40')]}).encode()
            path.write_bytes(raw)
            r = self.run_cli(path)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout), evaluate({'points': [point(oid='2.40')]}))
            self.assertEqual(r.stderr, '')
            self.assertEqual(path.read_bytes(), raw)

    def test_actual_cli_strict_json_size_and_private_errors(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'private-marker.json'
            cases = [b'{"points":[],"points":[]}', b'{"points":NaN}', b'\xff',
                     b'{} trailing', b'['*1100, b' '*1048577,
                     json.dumps({'points': [point(oid='1.40')]}).encode()]
            for raw in cases:
                path.write_bytes(raw)
                r = self.run_cli(path)
                self.assertEqual(r.returncode, 2)
                self.assertEqual(r.stdout, '')
                self.assertEqual(r.stderr, 'error: invalid or unreadable point inventory\n')
                self.assertEqual(path.read_bytes(), raw)
            path.unlink()
            self.assertEqual(self.run_cli(path).stderr, 'error: invalid or unreadable point inventory\n')

    @staticmethod
    def run_cli(path):
        script = Path(__file__).resolve().parents[1] / 'snmp_points.py'
        return subprocess.run([sys.executable, str(script), str(path)], capture_output=True,
                              text=True, timeout=10)


if __name__ == '__main__':
    unittest.main()
