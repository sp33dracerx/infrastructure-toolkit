import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from thermal_profile import evaluate


def fixture(duties=None,**changes):
    d=dict(storage=dict(volume_m3=1,density_kg_m3=1000,cp_kj_kg_k=4,delta_t_k=10,usable_fraction=.9,properties_note='Synthetic constants'),timestep_seconds=600,duties_kw=[10,20,40] if duties is None else duties)
    d.update(changes);return d


class ThermalProfileTests(unittest.TestCase):
    def test_analytic_deficit_depletion_and_immutable(self):
        d=fixture();before=copy.deepcopy(d);r=evaluate(d)
        self.assertEqual(r['initial_energy_kj'],36000);self.assertEqual(r['requested_energy_kj'],42000)
        self.assertEqual(r['rows'][-1]['remaining_energy_kj'],0)
        self.assertEqual(r['rows'][-1]['uncovered_energy_kj'],6000)
        self.assertEqual(r['first_depletion_interval'],dict(index=2,start_seconds=1200,end_seconds=1800))
        self.assertFalse(r['energy_covered']);self.assertFalse(r['equipment_access']);self.assertEqual(d,before)

    def test_exact_boundary_and_zero_intervals(self):
        r=evaluate(fixture([0,60,0]));self.assertTrue(r['energy_covered'])
        self.assertEqual(r['first_depletion_interval'],dict(index=1,start_seconds=600,end_seconds=1200))
        self.assertEqual(r['rows'][-1]['uncovered_energy_kj'],0)
        r=evaluate(fixture([0,0]));self.assertIsNone(r['first_depletion_interval'])
        self.assertEqual(r['rows'][-1]['remaining_energy_kj'],36000)

    def test_empty_initial_storage(self):
        d=fixture([0,10]);d['storage']['usable_fraction']=0;r=evaluate(d)
        self.assertEqual(r['first_depletion_interval'],dict(index=None,start_seconds=0,end_seconds=0))
        self.assertEqual(r['rows'][1]['uncovered_energy_kj'],6000)
        d['duties_kw']=[0];self.assertTrue(evaluate(d)['energy_covered'])

    def test_count_schema_and_numeric_rejections(self):
        self.assertEqual(len(evaluate(fixture([0]*1000))['rows']),1000)
        for bad in (None,[],{},dict(fixture(),extra=1),fixture([]),fixture([0]*1001),fixture([True]),fixture([-1]),fixture([float('nan')]),fixture(['1']),fixture([10],timestep_seconds=0),fixture([10],timestep_seconds=True),fixture([10],storage=[])):
            with self.subTest(bad=bad),self.assertRaises(ValueError):evaluate(bad)
        d=fixture();d['storage']['thermal_duty_kw']=1
        with self.assertRaises(ValueError):evaluate(d)

    def test_precision_range_and_scaling(self):
        for d in (fixture([1e308]),fixture([5e-324],timestep_seconds=5e-324),fixture([1e16,1],timestep_seconds=1),fixture([0,0],timestep_seconds=1e308)):
            with self.assertRaises(ValueError):evaluate(d)
        a=evaluate(fixture([10]));b=evaluate(fixture([20]));self.assertEqual(b['requested_energy_kj'],2*a['requested_energy_kj'])
        d=fixture([1]);d['storage']['volume_m3']=1e20
        with self.assertRaises(ValueError):evaluate(d)

    def test_actual_cli_success_and_private_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'profile.json';cmd=[sys.executable,str(Path(__file__).resolve().parents[1]/'thermal_profile.py'),str(p)]
            raw=json.dumps(fixture()).encode();p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout)['requested_energy_kj'],42000)
            self.assertEqual(p.read_bytes(),raw)
            for raw in (b'private-invalid',b'\xff',b'{"x":1,"x":2}',b' '*4194305,b'{}'):
                p.write_bytes(raw);r=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'');self.assertEqual(r.stderr,'error: invalid or unreadable thermal profile\n')


if __name__=='__main__':
    unittest.main()
