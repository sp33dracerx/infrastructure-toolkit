import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from mining_compare import compare


def fixture(financed=False):
    d=dict(capex_usd=1000,initial_btc_price_usd=10000,hashrate_ths=1000,power_kw=0,idle_kw=0,pool_fee=0,buy_fee=0,salvage_usd=1000,periods=[dict(days=30,budget_usd=500,btc_price_usd=10000,hashprice_usd_ph_day=0,uptime=1,electricity_usd_kwh=0,fixed_opex_usd=0)])
    if financed:d['financing']=dict(principal_usd=800,rate_per_period=0,term_periods=2,payment_timing='end')
    return d


class MiningCliInputTests(unittest.TestCase):
    def invoke(self,path):
        return subprocess.run([sys.executable,str(Path(__file__).resolve().parents[1]/'mining_compare.py'),str(path)],capture_output=True,text=True)

    def rejected(self,raw):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'private-scenario.json';p.write_bytes(raw);r=self.invoke(p)
            self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
            self.assertEqual(r.stderr,'error: invalid or unreadable mining scenario\n')
            self.assertEqual(p.read_bytes(),raw)

    def test_valid_outputs_exact_and_source_immutable(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'scenario.json'
            for financed in (False,True):
                d=fixture(financed);raw=json.dumps(d).encode();p.write_bytes(raw);r=self.invoke(p)
                self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(r.stderr,'')
                self.assertEqual(r.stdout,json.dumps(compare(d),indent=2,allow_nan=False)+'\n')
                self.assertEqual(p.read_bytes(),raw)

    def test_duplicate_top_and_escaped_key_rejected(self):
        s=json.dumps(fixture())
        for pair in ('"buy_fee":0.5','"buy_\\u0066ee":0.5'):
            self.rejected((s[:-1]+','+pair+'}').encode())

    def test_duplicate_nested_period_and_financing_rejected(self):
        s=json.dumps(fixture(True))
        self.rejected(s.replace('"budget_usd": 500','"budget_usd": 500, "budget_usd": 600').encode())
        self.rejected(s.replace('"principal_usd": 800','"principal_usd": 800, "principal_usd": 700').encode())

    def test_invalid_encoding_json_schema_and_depth_private(self):
        for raw in (b'\xff',b'private-invalid',b'{}',b'[]',b'null',b'['*2000+b'0'+b']'*2000,json.dumps(fixture()).replace('"buy_fee": 0','"buy_fee": NaN').encode()):
            with self.subTest(raw_length=len(raw)):self.rejected(raw)

    def test_exact_byte_limit_and_one_over(self):
        raw=json.dumps(fixture()).encode();raw+=b' '*(4194304-len(raw))
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'scenario.json';p.write_bytes(raw);r=self.invoke(p)
            self.assertEqual(r.returncode,0,r.stderr)
        self.rejected(raw+b' ')

    def test_missing_path_and_directory_private(self):
        with tempfile.TemporaryDirectory() as tmp:
            for p in (Path(tmp)/'private-missing.json',Path(tmp)):
                r=self.invoke(p);self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,'')
                self.assertEqual(r.stderr,'error: invalid or unreadable mining scenario\n')


if __name__=='__main__':
    unittest.main()
