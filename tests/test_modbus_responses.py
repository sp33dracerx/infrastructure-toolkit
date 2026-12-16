import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from modbus_responses import extract


def point(key, address, **kwargs):
    return dict(dict(id=key, device='unit', table='holding', address=address,
                     type='u16', word_order='single', scale=1, offset=0, unit='raw'), **kwargs)


def fixture():
    return dict(plan=dict(map=dict(points=[point('a', 0), point('b', 2, type='u32', word_order='little')]),
                          max_registers=125, max_gap=1),
                responses=[dict(device='unit', table='holding', address=0, quantity=4,
                                words=[12, 999, 2, 1])])


class Responses(unittest.TestCase):
    def test_gap_and_multiregister_decode(self):
        d = fixture()
        before = copy.deepcopy(d)
        r = extract(d)
        self.assertEqual([p['value'] for p in r['points']], [12, 65538])
        self.assertEqual(r['points'][1]['words'], [2, 1])
        self.assertFalse(r['sample_authenticity_verified'])
        self.assertFalse(r['sample_simultaneity_verified'])
        self.assertFalse(r['gap_readability_verified'])
        self.assertEqual(d, before)

    def test_namespace_and_order(self):
        d = fixture()
        d['plan']['map']['points'].append(point('c', 0, table='input'))
        d['responses'].insert(0, dict(device='unit', table='input', address=0, quantity=1, words=[8]))
        self.assertEqual([p['id'] for p in extract(d)['points']], ['a', 'b', 'c'])
        self.assertEqual(extract(d), extract(dict(d, responses=list(reversed(d['responses'])))))

    def test_identity_rejections(self):
        for key, value in [('device', 'other'), ('table', 'input'), ('address', 1),
                           ('quantity', 3), ('address', False), ('quantity', 4.0), ('device', [])]:
            d = fixture()
            d['responses'][0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError): extract(d)
        d = fixture()
        d['plan']['max_gap'] = 0
        d['responses'] *= 2
        with self.assertRaises(ValueError): extract(d)

    def test_word_rejections_including_gap(self):
        for words in ([1], [1]*5, [1, -1, 0, 0], [1, True, 0, 0], [1, 65536, 0, 0],
                      [1, 1.0, 0, 0], '1234'):
            d = fixture()
            d['responses'][0]['words'] = words
            with self.subTest(words=words), self.assertRaises(ValueError): extract(d)

    def test_structure_and_plan_rejections(self):
        for d in (None, {}, dict(fixture(), extra=1), dict(fixture(), responses=[]),
                  dict(fixture(), plan={}), dict(fixture(), responses=[None])):
            with self.subTest(d=d), self.assertRaises(ValueError): extract(d)
        d = fixture()
        d['responses'][0]['read_function'] = 3
        with self.assertRaises(ValueError): extract(d)

    def test_signed_scaling_and_nonfinite(self):
        d = fixture()
        d['plan']['map']['points'] = [point('a', 65535, type='s16', scale=0.5, offset=2)]
        d['responses'] = [dict(device='unit', table='holding', address=65535, quantity=1, words=[65534])]
        self.assertEqual(extract(d)['points'][0]['value'], 1)
        d = fixture()
        d['plan']['map']['points'][1].update(type='f32', word_order='big')
        d['responses'][0]['words'] = [1, 0, 32704, 0]
        with self.assertRaises(ValueError): extract(d)

    def test_actual_cli(self):
        script = Path(__file__).resolve().parents[1] / 'modbus_responses.py'
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sample.json'
            for content, code in [(json.dumps(fixture()).encode(), 0), (b'{}', 2),
                                  (b'\xff', 2), (b'{"plan":{},"plan":{},"responses":[]}', 2)]:
                path.write_bytes(content)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True)
                self.assertEqual(r.returncode, code, r.stderr)
                if code: self.assertEqual(r.stdout, b'')
                else: self.assertEqual(json.loads(r.stdout)['batch_count'], 1)
