import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from modbus_map import validate
from modbus_batches import plan_reads
from modbus_responses import extract
from modbus_pdu import decode as pdu


def point(key, address, kind='u16'):
    return dict(id=key,device='unit',table='holding',address=address,type=kind,
                word_order='single' if kind.endswith('16') else 'big',scale=1,offset=0,unit='raw')


class ModbusAudit(unittest.TestCase):
    def test_register_and_pdu_domain_edges(self):
        for kind,width in [('u16',1),('s16',1),('u32',2),('s32',2),('f32',2)]:
            for address in (0,65536-width):
                row=validate(dict(points=[point('a',address,kind)]))['points'][0]
                self.assertEqual(row['end_address'],address+width-1)
            for address in (-1,65537-width):
                with self.assertRaises(ValueError):validate(dict(points=[point('a',address,kind)]))
        words=list(range(125)); raw='03fa'+''.join(w.to_bytes(2,'big').hex() for w in words)
        self.assertEqual(pdu(dict(function=3,quantity=125,pdu_hex=raw))['words'],words)
        with self.assertRaises(ValueError):pdu(dict(function=3,quantity=126,pdu_hex=raw))

    def test_independent_batch_coverage_and_word_oracle(self):
        for base in (0,65530):
            for maximum in range(2,7):
                for gap in (0,1):
                    points=[point('a',base),point('b',base+2,'u32'),point('c',base+5)]
                    plan=dict(map=dict(points=points),max_registers=maximum,max_gap=gap)
                    saved=copy.deepcopy(plan); batches=plan_reads(plan)['batches']; seen=[]; responses=[]
                    for b in batches:
                        occupied=set()
                        self.assertLessEqual(b['quantity'],maximum)
                        self.assertLessEqual(b['address']+b['quantity'],65536)
                        for p in b['points']:
                            seen.append(p['id']); occupied.update(range(p['address'],p['end_address']+1))
                            self.assertEqual(p['request_offset_registers'],p['address']-b['address'])
                        self.assertEqual(b['gap_registers'],b['quantity']-len(occupied))
                        responses.append(dict(device=b['device'],table=b['table'],address=b['address'],
                                              quantity=b['quantity'],words=list(range(b['address'],b['address']+b['quantity']))))
                    self.assertEqual(sorted(seen),['a','b','c']);self.assertEqual(plan,saved)
                    doc=dict(plan=plan,responses=list(reversed(responses)))
                    result=extract(doc)
                    expected=[base,(base+2)*65536+base+3,base+5]
                    self.assertEqual([p['value'] for p in result['points']],expected)
                    if base==65530 and maximum==6 and gap==1:
                        with tempfile.TemporaryDirectory() as d:
                            path=Path(d)/'input.json';raw=json.dumps(doc).encode();path.write_bytes(raw)
                            script=Path(__file__).resolve().parents[1]/'modbus_responses.py'
                            r=subprocess.run([sys.executable,str(script),str(path)],capture_output=True,text=True,timeout=5)
                            self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(json.loads(r.stdout),result)
                            self.assertEqual(path.read_bytes(),raw)
                    bad=copy.deepcopy(doc);bad['responses'][0]['words'].pop()
                    with self.assertRaises(ValueError):extract(bad)

    def test_missing_path_cli_privacy(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'PRIVATE_PATH_MARKER.json'
            for name in ('modbus_map','modbus_batches','modbus_responses'):
                r=subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/(name+'.py')),str(path)],
                                 capture_output=True,text=True,timeout=5)
                self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
                self.assertNotIn('PRIVATE_PATH_MARKER',r.stderr);self.assertNotIn('Traceback',r.stderr)

    def test_duplicate_field_cli_privacy_and_immutable_input(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'input.json';raw=b'{"PRIVATE_FIELD_MARKER":0,"PRIVATE_FIELD_MARKER":1}';path.write_bytes(raw)
            for name in ('modbus_map','modbus_batches','modbus_responses'):
                r=subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/(name+'.py')),str(path)],
                                 capture_output=True,text=True,timeout=5)
                self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
                self.assertNotIn('PRIVATE_FIELD_MARKER',r.stderr);self.assertEqual(path.read_bytes(),raw)
