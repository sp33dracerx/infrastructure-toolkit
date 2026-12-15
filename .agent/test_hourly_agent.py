import base64
import datetime as dt
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import hourly_agent as agent


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "README.md").write_text("example")
        (self.root / ".agent").mkdir()
        self.now = "2026-12-15T14:00:00+00:00"

    def report(self, name="excel-copy"):
        return agent.build_report("example/" + name, "a" * 40, self.root, "example-run", self.now)

    def test_legacy_no_tests_is_partial(self):
        r = self.report()
        self.assertEqual(r["status"], "partial")
        self.assertIsNone(r["last_passing_checks_revision"])

    def test_zero_discovered_tests_cannot_pass(self):
        r = self.report("infrastructure-toolkit")
        self.assertEqual(r["checks"][1]["status"], "blocked")

    def test_fresh_domain_and_real_check_can_pass(self):
        tests = self.root / "tests"
        tests.mkdir()
        (tests / "test_example.py").write_text("example")
        for domain in ("engineering", "threat-intel"):
            (self.root / ".agent" / (domain + "-status.json")).write_text(json.dumps({
                "checked_at": self.now, "status": "checked_no_change"}))
        with patch.object(agent, "run_check", return_value={"status": "passed"}):
            r = self.report("infrastructure-toolkit")
        self.assertEqual(r["status"], "checked_no_change")

    def test_stale_future_and_blocked_domain_never_healthy(self):
        for when, status in [("2026-12-14T00:00:00+00:00", "changed_verified"),
                             ("2026-12-16T00:00:00+00:00", "checked_no_change"),
                             (self.now, "blocked")]:
            (self.root / ".agent" / "engineering-status.json").write_text(json.dumps({"checked_at": when, "status": status}))
            self.assertEqual(self.report()["status"], "partial")

    def test_malformed_domain_checkpoint_is_unknown_not_crash(self):
        values = [None, [], 123, "text", {}]
        values += [{"checked_at": stamp, "status": "checked_no_change"}
                   for stamp in (123, True, None, [], {}, "bad", "2026-12-15T14:00:00",
                                 "2026-12-15T15:00:00+01:00")]
        values += [{"checked_at": self.now, "status": state}
                   for state in (None, [], {}, "passed")]
        path = self.root / ".agent/engineering-status.json"
        for value in values:
            with self.subTest(value=value):
                path.write_text(json.dumps(value))
                result = self.report()
                self.assertEqual(result["status"], "partial")
                self.assertEqual(result["domain_checkpoints"],
                                 [{"domain": "engineering", "status": "unknown", "fresh": False}])

    def test_utc_checkpoint_age_boundaries(self):
        path = self.root / ".agent/engineering-status.json"
        cases = [("2026-12-15T14:00:00Z", True),
                 ("2026-12-15T12:00:00+00:00", True),
                 ("2026-12-15T11:59:59+00:00", False),
                 ("2026-12-15T14:00:01+00:00", False)]
        for stamp, fresh in cases:
            with self.subTest(stamp=stamp):
                path.write_text(json.dumps({"checked_at": stamp, "status": "partial"}))
                checkpoint = self.report()["domain_checkpoints"][0]
                self.assertEqual(checkpoint["fresh"], fresh)
                self.assertEqual(checkpoint["status"], "partial")

    def test_scepscrap_real_behavior_can_pass(self):
        tests = self.root / "tests"
        tests.mkdir()
        (tests / "test_product.py").write_text("import unittest\nclass Example(unittest.TestCase):\n def test_example(self): self.assertEqual(2+2,4)\n")
        (self.root / ".agent/engineering-status.json").write_text(json.dumps({
            "checked_at": self.now, "status": "changed_verified"}))
        before = Path.cwd()
        try:
            os.chdir(self.root)
            result = self.report("Scepscrap")
        finally:
            os.chdir(before)
        self.assertEqual(result["status"], "checked_no_change")
        self.assertEqual(result["checks"][1]["exit_code"], 0)

    def test_scepscrap_empty_suite_fails_even_with_test_filename(self):
        (self.root / "tests").mkdir()
        (self.root / "tests/test_empty.py").write_text("# no behavior tests\n")
        before = Path.cwd()
        try:
            os.chdir(self.root)
            result = self.report("Scepscrap")
        finally:
            os.chdir(before)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["checks"][1]["exit_code"], 2)

    def test_excel_copy_isolated_behavior_contract(self):
        tests = self.root / "tests"
        tests.mkdir()
        (self.root / "requirements.txt").write_text("")
        (self.root / ".agent/engineering-status.json").write_text(json.dumps({
            "checked_at": self.now, "status": "changed_verified"}))
        before = Path.cwd()
        try:
            os.chdir(self.root)
            for body, expected, code in [
                ("# empty suite\n", "blocked", 2),
                ("import unittest\nclass Product(unittest.TestCase):\n def test_value(self): self.assertEqual(2+2,5)\n", "blocked", 1),
                ("import unittest\nclass Product(unittest.TestCase):\n def test_value(self): self.assertEqual(2+2,4)\n", "checked_no_change", 0),
            ]:
                with self.subTest(expected=expected, code=code):
                    (tests / "test_product.py").write_text(body)
                    result = self.report("excel-copy")
                    self.assertEqual(result["status"], expected)
                    self.assertEqual(result["checks"][-1]["exit_code"], code)
        finally:
            os.chdir(before)

    def test_excel_copy_install_failure_never_runs_product(self):
        (self.root / "requirements.txt").write_text("invalid")
        with patch.object(agent, "run_check", side_effect=[
            {"status": "passed", "exit_code": 0},
            {"status": "failed", "exit_code": 1}]) as runner:
            result = self.report("excel-copy")
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(runner.call_count, 2)

    def test_failure_counter_and_prior_evidence_preserved(self):
        (self.root / "tests").mkdir()
        (self.root / "tests/test_example.py").write_text("example")
        (self.root / agent.PATH).write_text(json.dumps({"consecutive_failed_checks": 2,
                                                   "last_passing_checks_revision": "previous"}))
        with patch.object(agent, "run_check", return_value={"status": "failed", "exit_code": 1}):
            r = self.report("infrastructure-toolkit")
        self.assertEqual(r["status"], "blocked")
        self.assertEqual(r["consecutive_failed_checks"], 3)
        self.assertEqual(r["last_passing_checks_revision"], "previous")

    def test_corrupt_state_preserved(self):
        path = self.root / agent.PATH
        path.write_text("{bad")
        with self.assertRaises(ValueError):
            self.report()
        self.assertEqual(path.read_text(), "{bad")

    def test_publisher_uses_sha_and_verifies_bytes(self):
        calls = []
        content = None
        def client(repo, token, suffix, method="GET", payload=None):
            nonlocal content
            calls.append((method, suffix, payload))
            if method == "PUT":
                content = payload["content"]
                return {"commit": {"sha": "c" * 40}}
            return {"sha": "existing", "content": content} if content else {"sha": "existing"}
        agent.publish("example/excel-copy", "hidden", "main", self.report(), client)
        self.assertEqual(calls[1][2]["sha"], "existing")
        self.assertEqual(calls[2][1], "/contents/" + agent.PATH + "?ref=" + "c" * 40)

    def test_conflict_never_replayed(self):
        writes = []
        def client(repo, token, suffix, method="GET", payload=None):
            if method == "PUT":
                writes.append(payload)
                raise RuntimeError("GitHub PUT failed: HTTP 409")
            return {"sha": "existing"}
        with self.assertRaises(RuntimeError):
            agent.publish("example/excel-copy", "hidden", "main", self.report(), client)
        self.assertEqual(len(writes), 1)

    def test_mismatched_published_bytes_rejected(self):
        def client(repo, token, suffix, method="GET", payload=None):
            if method == "PUT":
                return {"commit": {"sha": "c" * 40}}
            return {"sha": "existing", "content": base64.b64encode(b"wrong").decode()}
        with self.assertRaises(RuntimeError):
            agent.publish("example/excel-copy", "hidden", "main", self.report(), client)

    def test_no_token_in_product_test_environment(self):
        with patch.dict(os.environ, {"GITHUB_TOKEN": "hidden", "GH_TOKEN": "hidden"}):
            with patch.object(agent.subprocess, "run") as runner:
                runner.return_value.returncode = 0
                agent.run_check(["example"])
                self.assertNotIn("GITHUB_TOKEN", runner.call_args.kwargs["env"])
                self.assertNotIn("GH_TOKEN", runner.call_args.kwargs["env"])

    def test_uncontracted_repository_rejected(self):
        with self.assertRaises(ValueError):
            agent.validate_repo("owner/unknown")


if __name__ == "__main__":
    unittest.main()
