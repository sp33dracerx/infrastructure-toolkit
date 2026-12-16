import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from modbus_batches import plan_reads
from test_modbus_map import point


def plan(points, maximum=125, gap=0):
    return {'map':{'points':points}, 'max_registers':maximum, 'max_gap':gap}


class BatchTests(unittest.TestCase):
    def test_adjacent_gap_and_offsets(self):
        points=[point(id='a'),point(id='b',address=2,type='u32',word_order='big')]
        self.assertEqual(len(plan_reads(plan(points))['batches']),2)
        r=plan_reads(plan(points,gap=1))['batches'][0]
        self.assertEqual((r['address'],r['quantity'],r['gap_registers']),(0,4,1))
        self.assertEqual([p['request_offset_registers'] for p in r['points']],[0,2])
        self.assertEqual(r['points'][1]['unit'],'degC')

    def test_span_limit_never_splits_points(self):
        points=[point(id='a'),point(id='b',address=1,type='u32',word_order='little')]
        self.assertEqual([x['quantity'] for x in plan_reads(plan(points,2))['batches']],[1,2])
        with self.assertRaises(ValueError):plan_reads(plan(points,1))
        points=[point(id=str(i),address=i) for i in range(126)]
        self.assertEqual([x['quantity'] for x in plan_reads(plan(points))['batches']],[125,1])

    def test_namespaces_and_functions(self):
        r=plan_reads(plan([point(id='a'),point(id='b',table='holding'),point(id='c',device='other')]))
        self.assertEqual(len(r['batches']),3)
        self.assertEqual(sorted(x['read_function'] for x in r['batches']),[3,4,4])
        self.assertFalse(r['device_access']);self.assertFalse(r['gap_readability_verified'])

    def test_boundary_and_large_gap(self):
        points=[point(id='a',address=65411),point(id='b',address=65534,type='u32',word_order='big')]
        self.assertEqual(plan_reads(plan(points,gap=124))['batches'][0]['quantity'],125)
        points[0]['address']=65410
        self.assertEqual(len(plan_reads(plan(points,gap=124))['batches']),2)

    def test_determinism_and_immutable(self):
        p=plan([point(id='b',address=1),point(id='a')]);saved=copy.deepcopy(p)
        a=plan_reads(p);p['map']['points'].reverse()
        self.assertEqual(a,plan_reads(p));p['map']['points'].reverse();self.assertEqual(p,saved)
        a['batches'][0]['points'][0]['unit']='changed';self.assertEqual(p,saved)

    def test_invalid_policy_and_map(self):
        for key,values in [('max_registers',[0,126,True,1.5,'1']),('max_gap',[-1,125,False,None])]:
            for value in values:
                p=plan([point()]);p[key]=value
                with self.subTest(key=key,value=value),self.assertRaises(ValueError):plan_reads(p)
        for p in ({},None,{'map':{}},plan([point(),point()]),plan([])):
            with self.assertRaises(ValueError):plan_reads(p)

    def test_actual_cli_and_no_partial_json(self):
        script=Path(__file__).resolve().parents[1]/'modbus_batches.py'
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'plan.json'
            for raw,code in [(json.dumps(plan([point()])).encode(),0),(b'{}',2),(b'{"map":{},"map":{}}',2),(b'\xff',2)]:
                path.write_bytes(raw)
                r=subprocess.run([sys.executable,str(script),str(path)],capture_output=True,text=True,timeout=5)
                self.assertEqual(r.returncode,code,r.stderr);self.assertEqual(path.read_bytes(),raw)
                if code:self.assertEqual(r.stdout,'')
                else:self.assertEqual(json.loads(r.stdout)['batches'][0]['quantity'],1)
