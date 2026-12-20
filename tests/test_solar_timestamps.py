import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from solar_bess import simulate
from test_solar_bess import plan


def stamped():
    p = plan()
    for row, start in zip(p['intervals'], ('2024-02-29T23:00:00Z', '2024-03-01T00:00:00Z')):
        row['start_utc'] = start
    return p


class SolarTimestampTests(unittest.TestCase):
    def test_continuity_rollover_and_legacy_parity(self):
        p = stamped()
        saved = copy.deepcopy(p)
        result = simulate(p)
        self.assertEqual(result['intervals'][0]['end_utc'], '2024-03-01T00:00:00Z')
        self.assertEqual(result['intervals'][1]['end_utc'], '2024-03-01T01:00:00Z')
        for row, source in zip(result['intervals'], p['intervals']):
            self.assertEqual(row.pop('start_utc'), source['start_utc'])
            row.pop('end_utc')
        self.assertEqual(result, simulate(plan()))
        self.assertEqual(p, saved)
        self.assertNotIn('start_utc', simulate(plan())['intervals'][0])

    def test_variable_duration_year_rollover_and_reserve(self):
        p = stamped()
        p['intervals'][0].update(start_utc='2024-12-31T23:59:59Z', seconds=1, reserve_wh=400)
        p['intervals'][1].update(start_utc='2025-01-01T00:00:00Z', seconds=86400)
        result = simulate(p)['intervals']
        self.assertEqual(result[0]['end_utc'], '2025-01-01T00:00:00Z')
        self.assertEqual(result[1]['end_utc'], '2025-01-02T00:00:00Z')
        self.assertEqual(result[0]['reserve_wh'], 400)

    def test_gap_overlap_duplicate_and_reverse_rejected(self):
        for start in ('2024-03-01T00:00:01Z', '2024-02-29T23:59:59Z',
                      '2024-02-29T23:00:00Z', '2024-02-29T22:00:00Z'):
            p = stamped()
            p['intervals'][1]['start_utc'] = start
            saved = copy.deepcopy(p)
            with self.subTest(start=start), self.assertRaises(ValueError):
                simulate(p)
            self.assertEqual(p, saved)
        for index in (0, 1):
            p = stamped()
            del p['intervals'][index]['start_utc']
            with self.subTest(missing=index), self.assertRaises(ValueError):
                simulate(p)

    def test_strict_syntax_calendar_and_types(self):
        invalid = [None, True, 1, [], {}, '', '2024-03-01', '2024-03-01T00:00:00',
                   '2024-03-01T00:00:00+00:00', '2024-03-01T00:00:00-00:00',
                   '2024-03-01T00:00:00.0Z', '2024-03-01t00:00:00z',
                   '2024-03-01 00:00:00Z', '2024-03-01T00:00:00Z\n',
                   '2023-02-29T00:00:00Z', '0000-01-01T00:00:00Z',
                   '2024-13-01T00:00:00Z', '2024-03-01T24:00:00Z',
                   '2016-12-31T23:59:60Z', '２０２４-03-01T00:00:00Z', 'x' * 1000]
        for start in invalid:
            p = plan(intervals=[dict(seconds=1, solar_w=0, critical_w=0, mining_w=0, start_utc=start)])
            with self.subTest(start=start), self.assertRaises(ValueError):
                simulate(p)

    def test_calendar_bounds_and_end_overflow(self):
        row = dict(seconds=1, solar_w=0, critical_w=0, mining_w=0)
        for start, end in (('0001-01-01T00:00:00Z', '0001-01-01T00:00:01Z'),
                           ('9999-12-31T23:59:58Z', '9999-12-31T23:59:59Z')):
            r = simulate(plan(intervals=[dict(row, start_utc=start)]))['intervals'][0]
            self.assertEqual(r['end_utc'], end)
        with self.assertRaises(ValueError):
            simulate(plan(intervals=[dict(row, start_utc='9999-12-31T23:59:59Z')]))

    def test_actual_cli_success_rejection_and_immutable_input(self):
        script = Path(__file__).resolve().parents[1] / 'solar_bess.py'
        valid = stamped()
        gap = copy.deepcopy(valid)
        gap['intervals'][1]['start_utc'] = '2024-03-01T00:00:01Z'
        overflow = plan(intervals=[dict(seconds=1, solar_w=0, critical_w=0, mining_w=0,
                                       start_utc='9999-12-31T23:59:59Z')])
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'plan.json'
            for p, code in ((valid, 0), (plan(), 0), (gap, 2), (overflow, 2)):
                raw = json.dumps(p).encode()
                path.write_bytes(raw)
                r = subprocess.run([sys.executable, str(script), str(path)], capture_output=True,
                                   text=True, timeout=5)
                self.assertEqual(r.returncode, code, r.stderr)
                self.assertEqual(path.read_bytes(), raw)
                if code:
                    self.assertEqual(r.stdout, '')
                    self.assertEqual(r.stderr, 'error: invalid or unreadable solar/BESS plan\n')
                else:
                    self.assertEqual(json.loads(r.stdout), simulate(p))


if __name__ == '__main__':
    unittest.main()
