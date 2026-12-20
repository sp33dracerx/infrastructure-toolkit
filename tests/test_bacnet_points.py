import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from bacnet_points import evaluate, MAX_POINTS, MAX_BYTES


def point(device='synthetic.a', kind=3, instance=15, unit='degC'):
    return dict(device=device, object_type=kind, instance=instance, unit=unit)


class PointInventoryTests(unittest.TestCase):
    def test_known_identifier_sort_scope_and_immutable(self):
        plan = {'points': [point('synthetic.b'), point(), point(instance=16)]}
        before = copy.deepcopy(plan)
        r = evaluate(plan)
        self.assertEqual(plan, before)
        self.assertEqual([(p['device'], p['object_identifier']) for p in r['points']],
                         [('synthetic.a', 12582927), ('synthetic.a', 12582928), ('synthetic.b', 12582927)])
        self.assertEqual(r['device_count'], 2)
        self.assertFalse(r['units_verified'])
        self.assertFalse(r['semantic_validation'])
        self.assertFalse(r['network_access'])
        self.assertEqual(evaluate({'points': list(reversed(plan['points']))}), r)

    def test_duplicate_within_device_rejected_even_different_unit(self):
        with self.assertRaises(ValueError):
            evaluate({'points': [point(), point(unit='unknown')]})
        self.assertEqual(len(evaluate({'points': [point(), point('Synthetic.a')]})['points']), 2)

    def test_strict_fields_identifiers_and_units(self):
        for bad in [None, [], {}, {'points': []}, {'points': [], 'extra': 1}]:
            with self.subTest(bad=bad), self.assertRaises(ValueError): evaluate(bad)
        for patch in [dict(device=''), dict(device='a b'), dict(device='x'*65),
                      dict(unit=''), dict(unit=' '), dict(unit=' degC'), dict(unit='x'*65),
                      dict(unit='\n'), dict(unit='\u00e9'), dict(unit=None), dict(extra=1)]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                evaluate({'points': [dict(point(), **patch)]})
        p = point(); del p['unit']
        with self.assertRaises(ValueError): evaluate({'points': [p]})

    def test_numeric_bounds_and_boolean_rejection(self):
        r = evaluate({'points': [point(kind=0, instance=0), point(kind=1023, instance=4194303)]})
        self.assertEqual([p['object_identifier'] for p in r['points']], [0, 4294967295])
        for patch in [dict(object_type=True), dict(object_type=1.0), dict(object_type=1024),
                      dict(instance=-1), dict(instance='15'), dict(instance=4194304)]:
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                evaluate({'points': [dict(point(), **patch)]})

    def test_point_count_boundary(self):
        points = [point(instance=i) for i in range(MAX_POINTS)]
        self.assertEqual(len(evaluate({'points': points})['points']), MAX_POINTS)
        with self.assertRaises(ValueError): evaluate({'points': points+[point(instance=MAX_POINTS)]})

    def test_actual_cli_json_rejections_private_errors_immutable(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root) / 'private-input.json'
            cmd = [sys.executable, str(Path(__file__).resolve().parents[1]/'bacnet_points.py'), str(p)]
            good = json.dumps({'points': [point()]})
            for raw, code in [(good.encode(), 0), (b'{"points":[],"points":[]}', 2),
                              (b'{"points":NaN}', 2), (b'\xff', 2),
                              (b' '*(MAX_BYTES+1), 2), (b'['*1100, 2), (b'private garbage', 2)]:
                p.write_bytes(raw)
                run = subprocess.run(cmd, capture_output=True)
                self.assertEqual(run.returncode, code, run.stderr)
                self.assertEqual(p.read_bytes(), raw)
                if code:
                    self.assertEqual(run.stdout, b'')
                    self.assertEqual(run.stderr, b'error: invalid or unreadable point inventory\n')
                else: self.assertEqual(json.loads(run.stdout), evaluate({'points': [point()]}))
            p.unlink()
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 2)
