import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from cgminer_pools import normalize


def response(rows=None):
    return {'id':1,'STATUS':[{'STATUS':'S','Code':7,'When':100}],
            'POOLS':rows if rows is not None else [{'POOL':0,'Status':'Alive','Accepted':10,'Rejected':2,'Stale':1}]}


class PoolTests(unittest.TestCase):
    def test_counts_sort_and_response_scoped_indices(self):
        rows=[{'POOL':9,'Status':'Disabled','Accepted':0,'Rejected':0,'Stale':0},
              {'POOL':2,'Status':'Alive','Accepted':2**63-1}]
        source=response(rows);before=copy.deepcopy(source);out=normalize(source)
        self.assertEqual(out['pools'],[
            {'pool_index':2,'reported_status':'Alive','accepted_shares':2**63-1,'rejected_shares':None,'stale_shares':None},
            {'pool_index':9,'reported_status':'Disabled','accepted_shares':0,'rejected_shares':0,'stale_shares':0}])
        self.assertEqual(source,before);self.assertEqual(out['source_request_time_unix_seconds'],100)
        self.assertIsNone(out['measurement_time']);self.assertFalse(out['freshness_verified'])
        self.assertFalse(out['authenticity_verified']);self.assertFalse(out['device_access'])

    def test_absence_differs_from_present_invalid(self):
        for key in ('Accepted','Rejected','Stale'):
            self.assertIsNone(normalize(response([{'POOL':0,'Status':'Unknown'}]))['pools'][0][{'Accepted':'accepted_shares','Rejected':'rejected_shares','Stale':'stale_shares'}[key]])
            for value in (None,-1,True,1.5,'3',2**63,float('nan')):
                with self.subTest(key=key,value=value),self.assertRaises(ValueError):
                    normalize(response([{'POOL':0,'Status':'Alive',key:value}]))

    def test_all_reported_statuses_and_invalid_labels(self):
        for state in ('Alive','Dead','Disabled','Rejecting','Unknown'):
            self.assertEqual(normalize(response([{'POOL':0,'Status':state}]))['pools'][0]['reported_status'],state)
        for state in (None,{},'alive','Healthy','private-marker'):
            with self.assertRaises(ValueError):normalize(response([{'POOL':0,'Status':state}]))

    def test_bad_envelope_indices_and_limits(self):
        cases=[None,[],{},dict(response(),id=True),dict(response(),id=2),dict(response(),STATUS=[]),
               dict(response(),STATUS=[{'STATUS':'E','Code':8,'When':100}]),
               dict(response(),STATUS=[{'STATUS':'S','Code':True,'When':100}]),
               dict(response(),STATUS=[{'STATUS':'S','Code':7,'When':-1}]),
               response([]),response([None]),response([{'POOL':0,'Status':'Alive'}]*2),
               response([{'POOL':0,'Status':'Alive'}]*4097)]
        for index in (None,True,-1,2**31,1.0,'0'):
            cases.append(response([{'POOL':index,'Status':'Alive'}]))
        for case in cases:
            with self.subTest(case=str(case)[:80]),self.assertRaises(ValueError):normalize(case)

    def test_allowlist_omits_private_unknown_and_message_data(self):
        source=response();source['STATUS'][0].update(Msg='private-marker',Description='private-marker')
        source['POOLS'][0].update(URL='private-marker',User='private-marker',Proxy='private-marker',
                                  Password='private-marker',**{'Stratum URL':'private-marker','nested':{'secret':'private-marker'}})
        source['private-marker']='private-marker'
        out=normalize(source)
        self.assertNotIn('private-marker',json.dumps(out))
        self.assertEqual(set(out['pools'][0]),{'pool_index','reported_status','accepted_shares','rejected_shares','stale_shares'})

    def test_actual_cli_success_errors_and_immutable_capture(self):
        script=Path(__file__).resolve().parents[1]/'cgminer_pools.py'
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'response.json';raw=json.dumps(response()).encode();path.write_bytes(raw)
            cmd=[sys.executable,str(script),str(path)]
            run=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr);self.assertEqual(json.loads(run.stdout)['pools'][0]['accepted_shares'],10)
            self.assertEqual(raw,path.read_bytes())
            for bad in (b'\xff',b'{',b'{"private-marker":1,"private-marker":2}',b'{}',b' '*4194305):
                path.write_bytes(bad);run=subprocess.run(cmd,capture_output=True,text=True)
                self.assertEqual(run.returncode,2);self.assertEqual(run.stdout,'')
                self.assertNotIn('private-marker',run.stderr);self.assertNotIn('Traceback',run.stderr)
                self.assertEqual(path.read_bytes(),bad)
