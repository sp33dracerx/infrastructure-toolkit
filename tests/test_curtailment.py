import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import curtailment as c


def plan(caps=(800, 400, 800, 800)):
    return dict(step_seconds=60, restart_seconds=120, margin_w=100,
                loads=[dict(id='a', power_w=300, priority=0), dict(id='b', power_w=300, priority=1)],
                profile=[dict(cap_w=x, critical_w=100) for x in caps])


class CurtailmentTests(unittest.TestCase):
    def test_priority_restart_and_exact_boundary(self):
        r = c.simulate(plan())
        self.assertEqual([s['on'] for s in r['steps']], [['a','b'], ['a'], ['a'], ['a','b']])
        self.assertEqual(r['steps'][1]['shed'], ['b'])
        self.assertEqual(r['flexible_energy_wh'], 30)

    def test_start_margin_and_running_retention(self):
        r = c.simulate(plan((499,500,400)))
        self.assertEqual([s['on'] for s in r['steps']], [[],['a'],['a']])

    def test_critical_infeasibility_explicit(self):
        r = c.simulate(plan((99,)))
        self.assertFalse(r['critical_feasible'])
        self.assertEqual(r['steps'][0]['critical_deficit_w'], 1)
        self.assertEqual(r['steps'][0]['flexible_w'], 0)
        self.assertEqual(r['steps'][0]['modeled_demand_w'], 100)

    def test_id_tie_order_and_input_immutable(self):
        p = plan((500,)); p['loads'][1]['priority'] = 0; p['loads'].reverse()
        before = copy.deepcopy(p)
        self.assertEqual(c.simulate(p)['steps'][0]['on'], ['a'])
        self.assertEqual(p, before)

    def test_zero_delay_restarts_next_step(self):
        p = plan((800,100,800)); p['restart_seconds'] = 0
        self.assertEqual([s['on'] for s in c.simulate(p)['steps']], [['a','b'],[],['a','b']])

    def test_invalid_numbers_fields_duplicates(self):
        for bad in [True, 1.5, -1, float('inf'), '100']:
            p = plan(); p['margin_w'] = bad
            with self.assertRaises(ValueError): c.simulate(p)
        p = plan(); p['loads'][1]['id'] = 'a'
        with self.assertRaises(ValueError): c.simulate(p)
        p = plan(); p['profile'][0]['extra'] = 1
        with self.assertRaises(ValueError): c.simulate(p)

    def test_profile_bounds_and_cap_invariant(self):
        p = plan(tuple(range(0,1000,7)))
        for s in c.simulate(p)['steps']:
            self.assertLessEqual(s['flexible_w'], max(0,s['cap_w']-s['critical_w']))
        p['profile'] = []
        with self.assertRaises(ValueError): c.simulate(p)

    def test_cli_exit_contract(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'plan.json'
            for p, code in [(plan(),0),(plan((0,)),1),({},2)]:
                path.write_text(json.dumps(p))
                r = subprocess.run([sys.executable, str(Path(c.__file__)), str(path)],capture_output=True)
                self.assertEqual(r.returncode,code,r.stderr)
