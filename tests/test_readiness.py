"""Synthetic offline graph/status and actual CLI acceptance checks."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from readiness import evaluate


def task(key, status="pass", requires=(), evidence=("synthetic-record",)):
    return dict(id=key, status=status, requires=list(requires), evidence=list(evidence))


def run(*tasks):
    return evaluate({"tasks": list(tasks)})


class ReadinessTests(unittest.TestCase):
    def test_complete_diamond(self):
        result = run(task("d", requires=["b", "c"]), task("c", requires=["a"]),
                     task("b", requires=["a"]), task("a"))
        self.assertEqual([x["id"] for x in result["tasks"]], list("abcd"))
        self.assertEqual(result["counts"], {"pass": 4, "fail": 0, "unknown": 0, "blocked": 0})
        self.assertTrue(result["all_declared_tasks_pass"])
        self.assertFalse(result["evidence_contents_verified"])
        self.assertEqual(result["equipment_authorization"], "none")

    def test_pass_needs_evidence_and_transitive_prerequisites(self):
        rows = run(task("a", evidence=[]), task("b", requires=["a"]),
                   task("c", requires=["b"]))["tasks"]
        self.assertEqual([x["effective_status"] for x in rows], ["unknown", "blocked", "blocked"])
        self.assertEqual(rows[1]["reported_status"], "pass")
        self.assertEqual(rows[2]["blocked_by"], ["b"])
        self.assertIn("missing_evidence", rows[0]["reasons"])

    def test_unknown_with_evidence_stays_unknown(self):
        self.assertEqual(run(task("a", "unknown"))["tasks"][0]["effective_status"], "unknown")

    def test_failure_preserved_despite_unresolved_prerequisites(self):
        rows = run(task("a", "unknown"), task("b", "fail", ["a"], []),
                   task("c", requires=["b"]))["tasks"]
        self.assertEqual(rows[1]["effective_status"], "fail")
        self.assertEqual(rows[1]["blocked_by"], ["a"])
        self.assertFalse(rows[1]["prerequisites_satisfied"])
        self.assertEqual(rows[2]["effective_status"], "blocked")

    def test_missing_prerequisite(self):
        with self.assertRaisesRegex(ValueError, "missing prerequisite"):
            run(task("a", requires=["absent"]))

    def test_cycle_in_disconnected_component(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            run(task("ok"), task("a", requires=["b"]), task("b", requires=["a"]))

    def test_duplicate_ids_self_and_duplicate_edges(self):
        for tasks in ([task("a"), task("a")], [task("a", requires=["a"])],
                      [task("a"), task("b", requires=["a", "a"])]):
            with self.subTest(tasks=tasks), self.assertRaises(ValueError):
                run(*tasks)

    def test_schema_types_and_limits(self):
        invalid = [None, {}, {"tasks": []}, {"tasks": {}}, {"tasks": [task("a")], "typo": 1}]
        for field, value in [("id", "bad id"), ("id", []), ("id", "x" * 65),
                             ("status", "PASS"), ("status", []), ("requires", "a"),
                             ("requires", [3]), ("evidence", "ref"), ("evidence", [None]),
                             ("evidence", [" "]), ("evidence", ["a\nb"]),
                             ("evidence", ["x" * 2049]), ("evidence", ["x", "x"])]:
            record = task("a")
            record[field] = value
            invalid.append({"tasks": [record]})
        invalid.extend([{"tasks": [dict(task("a"), typo=1)]}, {"tasks": [{}]},
                        {"tasks": [task(str(i)) for i in range(10001)]}])
        for plan in invalid:
            with self.subTest(plan=str(plan)[:120]), self.assertRaises(ValueError):
                evaluate(plan)

    def test_evidence_and_edge_bounds(self):
        with self.assertRaisesRegex(ValueError, "at most 100"):
            run(task("a", evidence=[str(i) for i in range(101)]))
        nodes = [task(str(i), requires=[str(j) for j in range(i)]) for i in range(449)]
        with self.assertRaisesRegex(ValueError, "100000"):
            run(*nodes)

    def test_long_chain_without_recursion(self):
        result = run(*(task(str(i), requires=[str(i - 1)] if i else []) for i in range(1500)))
        self.assertTrue(result["all_declared_tasks_pass"])
        self.assertEqual(result["tasks"][-1]["id"], "1499")

    def test_deterministic_no_mutation_or_evidence_io(self):
        tasks = [task("b", requires=["a"], evidence=["https://invalid.example/no-fetch", "/absent"]), task("a")]
        original = copy.deepcopy(tasks)
        expected = run(*tasks)
        self.assertEqual(expected, run(*reversed(tasks)))
        self.assertEqual(original, tasks)

    def test_real_cli_complete_incomplete_invalid_and_duplicate_json(self):
        script = Path(__file__).resolve().parents[1] / "readiness.py"
        cases = [(json.dumps({"tasks": [task("a")]}), 0),
                 (json.dumps({"tasks": [task("a", "unknown")]}), 1),
                 (json.dumps({"tasks": [task("a", requires=["missing"])]}), 2),
                 ('{"tasks":[],"tasks":[]}', 2), ("{", 2), ("\ud800", 2)]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            for content, code in cases:
                path.write_bytes(content.encode("utf-8", errors="surrogatepass"))
                result = subprocess.run([sys.executable, str(script), str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, code, result.stderr)
                if code < 2:
                    self.assertEqual(json.loads(result.stdout)["all_declared_tasks_pass"], code == 0)
                else:
                    self.assertIn("error:", result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertEqual(result.stdout, "")


if __name__ == "__main__":
    unittest.main()
