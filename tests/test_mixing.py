import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import mixing


def document(m1=1, cp1=4, t1=20, m2=3, cp2=4, t2=40):
    return {'streams': [dict(mass_kg_s=m1, cp_kj_kg_k=cp1, temperature_c=t1),
                        dict(mass_kg_s=m2, cp_kj_kg_k=cp2, temperature_c=t2)]}


class MixingTests(unittest.TestCase):
    def test_analytical_and_immutable(self):
        d = document(); before = copy.deepcopy(d); r = mixing.mix(d)
        self.assertEqual(r['outlet_temperature_c'], 35)
        self.assertEqual(r['total_mass_kg_s'], 4)
        self.assertEqual(r['heat_capacity_rates_kw_k'], [4, 12])
        self.assertEqual(r['total_heat_capacity_rate_kw_k'], 16)
        self.assertEqual(d, before)
        self.assertFalse(r['properties_verified'])
        self.assertEqual(r['equipment_authorization'], 'none')

    def test_different_cp_and_energy_balance(self):
        for m1, cp1, t1, m2, cp2, t2 in [(1, 1, 0, 1, 3, 100), (2, 4, -20, 1, 2, 30), (3, 2, 80, 2, 3, 20)]:
            r = mixing.mix(document(m1, cp1, t1, m2, cp2, t2))
            out = r['outlet_temperature_c']
            self.assertAlmostEqual(m1*cp1*(out-t1)+m2*cp2*(out-t2), 0)
            self.assertTrue(min(t1,t2) <= out <= max(t1,t2))
        self.assertEqual(mixing.mix(document(1,1,0,1,3,100))['outlet_temperature_c'], 75)

    def test_zero_stream_equal_temperatures_and_zero_total(self):
        self.assertEqual(mixing.mix(document(0,4,100,2,4,10))['outlet_temperature_c'], 10)
        self.assertEqual(mixing.mix(document(t1=0,t2=0))['outlet_temperature_c'], 0)
        self.assertEqual(mixing.mix(document(t1=-273.15,t2=-273.15))['outlet_temperature_c'], -273.15)
        with self.assertRaises(ValueError): mixing.mix(document(0,4,20,0,4,40))

    def test_order_and_common_flow_scaling(self):
        d = document(); expected = mixing.mix(d)
        d['streams'].reverse(); r = mixing.mix(d)
        self.assertEqual(r['outlet_temperature_c'], expected['outlet_temperature_c'])
        self.assertEqual(r['heat_capacity_rates_kw_k'], list(reversed(expected['heat_capacity_rates_kw_k'])))
        r = mixing.mix(document(10,4,20,30,4,40))
        self.assertEqual(r['outlet_temperature_c'], expected['outlet_temperature_c'])
        self.assertEqual(r['total_mass_kg_s'], 10*expected['total_mass_kg_s'])

    def test_schema_and_numeric_rejection(self):
        for d in (None, [], {}, {'streams': []}, {'streams': document()['streams']*2}, dict(document(), extra=1)):
            with self.assertRaises(ValueError): mixing.mix(d)
        for key, values in [('mass_kg_s', [-1, True, '1', None, float('inf')]),
                            ('cp_kj_kg_k', [0, -1, True, float('nan')]),
                            ('temperature_c', [-273.16, '20', False, float('-inf')])]:
            for value in values:
                d = document(); d['streams'][0][key] = value
                with self.assertRaises(ValueError): mixing.mix(d)

    def test_numeric_range_and_avoided_intermediate_overflow(self):
        self.assertEqual(mixing.mix(document(1e300,1,1e300,1e300,1,1e300))['outlet_temperature_c'], 1e300)
        for d in (document(1e308,4,20,1e308,4,40), document(5e-324,5e-324,20,1,4,40), document(10**400,4,20)):
            with self.assertRaises(ValueError): mixing.mix(d)

    def test_actual_cli_success_and_fixed_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'input.json'
            for raw, code in [(json.dumps(document()).encode(),0), (b'{"private":1,"private":2}',2), (b'\xff',2), (b' '*(4*1024*1024+1),2), (b'{}',2)]:
                path.write_bytes(raw)
                r = subprocess.run([sys.executable,mixing.__file__,str(path)],capture_output=True)
                self.assertEqual(r.returncode,code,r.stderr)
                if code == 0: self.assertEqual(json.loads(r.stdout)['outlet_temperature_c'],35)
                else:
                    self.assertEqual(r.stdout,b'')
                    self.assertEqual(r.stderr,b'error: invalid or unreadable mixing input\n')


if __name__ == '__main__':
    unittest.main()
