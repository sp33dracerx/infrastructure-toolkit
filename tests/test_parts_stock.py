import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import parts_stock


def item(**values):
    result = dict(id='synthetic_part', on_hand=10, reserved=3, on_order=2,
                  lead_time_demand=12, safety_stock=4, pack_size=5)
    result.update(values)
    return result


def row(**values):
    return parts_stock.plan({'items': [item(**values)]})['items'][0]


class StockTests(unittest.TestCase):
    def test_analytical_immutable_and_no_orders(self):
        d = {'items': [item()]}; before = copy.deepcopy(d); r = parts_stock.plan(d)
        self.assertEqual(r['items'][0], dict(id='synthetic_part', available_now=7,
            uncovered_reservations_now=0, inventory_position=9, target_position=16,
            lead_time_demand_shortfall=3, unrounded_reorder=7, suggested_reorder=10,
            pack_excess=3, projected_position_after_reorder=19))
        self.assertEqual(d, before)
        self.assertFalse(r['orders_placed']); self.assertFalse(r['stock_verified'])

    def test_negative_position_never_clamped_before_reorder(self):
        r = row(on_hand=1, reserved=10, on_order=2, lead_time_demand=3, safety_stock=2, pack_size=1)
        self.assertEqual((r['available_now'],r['uncovered_reservations_now']), (0,9))
        self.assertEqual((r['inventory_position'],r['unrounded_reorder'],r['suggested_reorder']), (-7,12,12))
        self.assertEqual(r['lead_time_demand_shortfall'],10)
        self.assertEqual(r['projected_position_after_reorder'],5)
        r = row(on_hand=0,reserved=4,on_order=100)
        self.assertEqual(r['uncovered_reservations_now'],4)
        self.assertEqual(r['suggested_reorder'],0)

    def test_threshold_pack_boundaries_and_zero(self):
        for position, expected in [(16,0),(17,0),(15,5),(11,5),(10,10)]:
            self.assertEqual(row(on_hand=position,reserved=0,on_order=0)['suggested_reorder'],expected)
        self.assertEqual(row(on_hand=0,reserved=0,on_order=0,lead_time_demand=0,safety_stock=0)['suggested_reorder'],0)
        r = row(on_hand=0,reserved=0,on_order=0,lead_time_demand=10**12,safety_stock=10**12,pack_size=10**12)
        self.assertEqual(r['suggested_reorder'],2*10**12)
        for demand in range(20):
            r = row(on_hand=0,reserved=0,on_order=0,lead_time_demand=demand,safety_stock=0,pack_size=3)
            self.assertGreaterEqual(r['projected_position_after_reorder'],demand)
            self.assertTrue(0 <= r['pack_excess'] < 3)

    def test_deterministic_order_and_separate_units(self):
        d = {'items': [item(id='z'),item(id='a',pack_size=1)]}
        expected = parts_stock.plan(d); d['items'].reverse()
        self.assertEqual(parts_stock.plan(d),expected)
        self.assertEqual([x['id'] for x in expected['items']],['a','z'])
        self.assertNotIn('total_reorder',expected)

    def test_schema_identifiers_and_integer_bounds(self):
        for d in (None,[],{}, {'items':[]}, {'items':[item(),item()]}, {'items':[item(extra=1)]}, {'items':[item(id='bad id')]}):
            with self.assertRaises(ValueError): parts_stock.plan(d)
        for key in ('on_hand','reserved','on_order','lead_time_demand','safety_stock','pack_size'):
            for value in (-1,10**12+1,True,1.0,'1',None):
                with self.assertRaises(ValueError): row(**{key:value})
        with self.assertRaises(ValueError): row(pack_size=0)
        with self.assertRaises(ValueError): parts_stock.plan({'items':[item(id=str(i)) for i in range(10001)]})

    def test_actual_cli_success_and_fixed_private_error(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)/'parts.json'
            for raw,code in [(json.dumps({'items':[item()]}).encode(),0),(b'{"private":1,"private":2}',2),(b'\xff',2),(b' '*(4*1024*1024+1),2),(b'{}',2)]:
                p.write_bytes(raw)
                r = subprocess.run([sys.executable,parts_stock.__file__,str(p)],capture_output=True)
                self.assertEqual(r.returncode,code,r.stderr)
                if code == 0: self.assertEqual(json.loads(r.stdout)['items'][0]['suggested_reorder'],10)
                else:
                    self.assertEqual(r.stdout,b'')
                    self.assertEqual(r.stderr,b'error: invalid or unreadable parts-stock input\n')


if __name__ == '__main__':
    unittest.main()
