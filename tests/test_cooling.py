import json
from pathlib import Path
import subprocess
import sys
import unittest
from cooling import balance

BASE = dict(density_kg_m3=1000, cp_kj_kg_k=4, delta_t_k=5,
            properties_note='Synthetic test properties, not a fluid specification')

class CoolingTests(unittest.TestCase):
    def test_heat_reference(self):
        r = balance(**BASE, flow_m3h=3.6)
        self.assertAlmostEqual(r['mass_flow_kg_s'], 1)
        self.assertAlmostEqual(r['heat_kw'], 20)

    def test_flow_reference(self):
        self.assertAlmostEqual(balance(**BASE, heat_kw=20)['flow_m3h'], 3.6)

    def test_round_trip(self):
        for rho,cp,dt,flow in [(900,2,10,7),(1050,3.5,6,12),(1000,4,5,.01)]:
            props=dict(BASE,density_kg_m3=rho,cp_kj_kg_k=cp,delta_t_k=dt)
            heat=balance(**props,flow_m3h=flow)['heat_kw']
            self.assertAlmostEqual(balance(**props,heat_kw=heat)['flow_m3h'],flow)

    def test_no_water_defaults(self):
        with self.assertRaises(TypeError): balance(flow_m3h=1)
        r=balance(**dict(BASE,density_kg_m3=800,cp_kj_kg_k=2),flow_m3h=3.6)
        self.assertAlmostEqual(r['heat_kw'],8)

    def test_zero_load_and_flow(self):
        for arg in ({'heat_kw':0},{'flow_m3h':0}):
            r=balance(**BASE,**arg)
            self.assertEqual((r['flow_m3h'],r['mass_flow_kg_s'],r['heat_kw']),(0,0,0))

    def test_exactly_one_unknown(self):
        for arg in ({},{'heat_kw':1,'flow_m3h':1}):
            with self.assertRaises(ValueError): balance(**BASE,**arg)

    def test_invalid_properties(self):
        for key in ('density_kg_m3','cp_kj_kg_k','delta_t_k'):
            for val in (0,-1,True,'4',None,float('nan'),float('inf')):
                with self.subTest(key=key,val=val), self.assertRaises(ValueError):
                    balance(**dict(BASE,**{key:val}),heat_kw=20)

    def test_invalid_heat_and_flow(self):
        for key in ('heat_kw','flow_m3h'):
            for val in (-1,True,'1',float('nan'),float('inf')):
                with self.assertRaises(ValueError): balance(**BASE,**{key:val})

    def test_property_note(self):
        for note in ('','  ',None,2,'a'*2001):
            with self.assertRaises(ValueError): balance(**dict(BASE,properties_note=note),heat_kw=20)
        self.assertEqual(balance(**BASE,heat_kw=20)['properties_note'],BASE['properties_note'])

    def test_numerical_ranges(self):
        for args in (dict(BASE,cp_kj_kg_k=1e308,delta_t_k=1e308,heat_kw=1),
                     dict(BASE,flow_m3h=1e-323),dict(BASE,flow_m3h=1e308),
                     dict(BASE,cp_kj_kg_k=1e-300,delta_t_k=1e-300,heat_kw=1)):
            with self.assertRaises(ValueError): balance(**args)

    def test_actual_cli_and_error(self):
        script=Path(__file__).resolve().parents[1]/'cooling.py'
        args=[sys.executable,str(script),'--density-kg-m3','1000','--cp-kj-kg-k','4',
              '--delta-t-k','5','--properties-note','Synthetic example','--heat-kw','20']
        p=subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertAlmostEqual(json.loads(p.stdout)['flow_m3h'],3.6)
        args[-1]='nan'
        p=subprocess.run(args,capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertEqual(p.stdout,'')

if __name__ == '__main__': unittest.main()
