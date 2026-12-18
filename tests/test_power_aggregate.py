import copy
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from power_aggregate import aggregate


def load(identifier='a',**changes):
    return dict(dict(id=identifier,real_kw=80,displacement_pf=.8,reactive_direction='lagging'),**changes)


def scenario(loads=None):
    return dict(common_reference=True,sinusoidal=True,loads=[load()] if loads is None else loads)


class PowerAggregateTests(unittest.TestCase):
    def test_same_direction_analytic_sum_and_immutable(self):
        d=scenario([load('b'),load('a')]);before=copy.deepcopy(d);r=aggregate(d)
        self.assertEqual([x['id'] for x in r['loads']],['a','b'])
        self.assertAlmostEqual(r['real_kw'],160);self.assertAlmostEqual(r['reactive_kvar'],120)
        self.assertAlmostEqual(r['apparent_kva'],200);self.assertAlmostEqual(r['displacement_pf_model'],.8)
        self.assertEqual(d,before);self.assertFalse(r['measurement_verified']);self.assertFalse(r['equipment_access'])

    def test_opposed_reactive_cancel_not_scalar_sum(self):
        r=aggregate(scenario([load('a'),load('b',reactive_direction='leading')]))
        self.assertEqual((r['real_kw'],r['reactive_kvar'],r['apparent_kva']),(160,0,160))
        self.assertEqual(r['scalar_sum_kva'],200);self.assertEqual(r['displacement_pf_model'],1)
        self.assertEqual(r['net_reactive_direction'],'unity')
        r=aggregate(scenario([load('a',real_kw=40),load('b',reactive_direction='leading')]))
        self.assertLess(r['reactive_kvar'],0);self.assertEqual(r['net_reactive_direction'],'leading')

    def test_permutation_and_scaling(self):
        rows=[load('z',real_kw=20),load('A',real_kw=30,reactive_direction='leading'),load('m',displacement_pf=1)]
        r=aggregate(scenario(rows));self.assertEqual(r,aggregate(scenario(list(reversed(rows)))))
        scaled=copy.deepcopy(rows)
        for item in scaled:item['real_kw']*=2
        b=aggregate(scenario(scaled))
        self.assertAlmostEqual(b['apparent_kva'],2*r['apparent_kva'])
        self.assertAlmostEqual(math.hypot(b['real_kw'],b['reactive_kvar']),b['apparent_kva'])

    def test_zero_and_bounded_load_count(self):
        r=aggregate(scenario([load(real_kw=0)]))
        self.assertEqual(r['apparent_kva'],0);self.assertIsNone(r['displacement_pf_model'])
        self.assertEqual(r['net_reactive_direction'],'zero')
        rows=[load(str(i),real_kw=0) for i in range(1000)]
        self.assertEqual(len(aggregate(scenario(rows))['loads']),1000)
        for rows in ([],rows+[load('extra')]):
            with self.assertRaises(ValueError):aggregate(scenario(rows))

    def test_schema_identity_assumptions_and_numeric_failure(self):
        for bad in (None,[],{},dict(scenario(),extra=1)):
            with self.assertRaises(ValueError):aggregate(bad)
        for field in ('common_reference','sinusoidal'):
            for value in (False,1,None,'true'):
                d=scenario();d[field]=value
                with self.assertRaises(ValueError):aggregate(d)
        for rows in ([load(),load()], [load(id='bad space')], [load(id='x'*65)], [load(real_kw=-1)],
                     [load(displacement_pf=0)], [dict(load(),extra=1)], [None], [load('a',real_kw=1e308,displacement_pf=1),load('b',real_kw=1e308,displacement_pf=1)]):
            with self.subTest(rows=rows),self.assertRaises(ValueError):aggregate(scenario(rows))

    def test_actual_cli_and_fixed_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'loads.json';cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'power_aggregate.py'),str(p)]
            raw=json.dumps(scenario([load('a'),load('b',reactive_direction='leading')])).encode();p.write_bytes(raw)
            r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['apparent_kva'],160)
            self.assertEqual(raw,p.read_bytes())
            for raw in (b'private-invalid',b'\xff',b'{"x":1,"x":2}',b' '*4194305,b'{}'):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
                self.assertEqual(r.stderr,'error: invalid or unreadable power aggregation\n')


if __name__=='__main__':
    unittest.main()
