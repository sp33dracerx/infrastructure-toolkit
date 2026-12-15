"""Bounded repository verification and heartbeat publisher. Standard library only."""
import argparse
import base64
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

PATH = ".agent/runtime-status.json"
OWNERS = {
    "infrastructure-toolkit": ("infrastructure", ["engineering", "threat-intel"]),
    "ercot-mcp": ("ercot", ["ercot"]),
    "ercot-queue-explorer": ("ercot", ["ercot"]),
    "excel-copy": ("infrastructure", ["engineering"]),
    "Scepscrap": ("infrastructure", ["engineering"]),
}


def utcnow():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def validate_repo(repo):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("Invalid repository")
    if repo.split("/")[1] not in OWNERS:
        raise ValueError("Repository requires an explicit ownership/check contract")


def api(repo, token, suffix, method="GET", payload=None):
    """Retry read failures once; never blindly replay a potentially accepted write."""
    url = "https://api.github.com/repos/" + repo + suffix
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "repository-hourly-agent",
               "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json",
               "Authorization": "Bearer " + token}
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    for attempt in range(2 if method == "GET" else 1):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            if method == "GET" and attempt == 0 and exc.code in (500, 502, 503, 504):
                continue
            raise RuntimeError(f"GitHub {method} failed: HTTP {exc.code}") from None
        except (OSError, ValueError):
            if method == "GET" and attempt == 0:
                continue
            raise RuntimeError(f"GitHub {method} outcome unavailable; inspect before retry") from None


def run_check(command):
    # Product checks never receive the publisher's credential. Do not publish raw logs.
    env = {k: v for k, v in os.environ.items() if k not in ("GITHUB_TOKEN", "GH_TOKEN")}
    try:
        result = subprocess.run(command, env=env, timeout=240, check=False)
        return {"command": command, "status": "passed" if result.returncode == 0 else "failed",
                "exit_code": result.returncode}
    except (OSError, subprocess.TimeoutExpired):
        return {"command": command, "status": "blocked", "reason": "unavailable_or_timeout"}


def build_report(repo, revision, root, run_url, now=None):
    validate_repo(repo)
    now = now or utcnow()
    name = repo.split("/")[1]
    owner, domains = OWNERS[name]
    checks = [{"name": "readme", "status": "passed" if (root / "README.md").is_file() else "failed"}]
    if name in ("infrastructure-toolkit", "ercot-mcp", "ercot-queue-explorer"):
        # Guard unittest's otherwise successful zero-test result.
        files = list((root / "tests").glob("test_*.py"))
        checks.append(run_check([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"])
                      if files else {"name": "behavior_tests", "status": "blocked", "reason": "no_tests"})
        if name == "ercot-queue-explorer":
            checks.append(run_check(["node", "tests/test_changes_ui.js"]))
        if name == "ercot-mcp":
            checks.append(run_check([sys.executable, "tests/protocol_smoke.py"]))
    elif name == "excel-copy":
        if not (root / "requirements.txt").is_file():
            checks.append({"name": "dependencies", "status": "blocked", "reason": "missing_requirements"})
        else:
            # Fresh isolated environment; never rely on runner-global packages.
            with tempfile.TemporaryDirectory(prefix="workbook-check-") as directory:
                python = str(Path(directory) / "bin/python")
                checks.append(run_check([sys.executable, "-m", "venv", directory]))
                if checks[-1]["status"] == "passed":
                    checks.append(run_check([python, "-m", "pip", "install", "--disable-pip-version-check",
                                             "-r", str(root / "requirements.txt")]))
                    if checks[-1]["status"] == "passed":
                        script = ("import sys, unittest; suite=unittest.defaultTestLoader.discover('tests'); "
                                  "sys.exit(2) if suite.countTestCases()==0 else None; "
                                  "sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())")
                        checks.append(run_check([python, "-B", "-c", script]))
    elif name == "Scepscrap":
        # A test-looking filename alone must not make an empty suite pass.
        script = ("import sys, unittest; suite=unittest.defaultTestLoader.discover('tests'); "
                  "sys.exit(2) if suite.countTestCases()==0 else None; "
                  "sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())")
        checks.append(run_check([sys.executable, "-c", script]))
    else:
        checks.append({"name": "behavior_tests", "status": "blocked", "reason": "no_runnable_product_test_contract"})
    checkpoints = []
    for domain in domains:
        path = root / ".agent" / (domain + "-status.json")
        try:
            value = json.loads(path.read_text())
            if not isinstance(value, dict) or not isinstance(value.get("checked_at"), str):
                raise ValueError("Checkpoint must be an object with a timestamp string")
            stamp = dt.datetime.fromisoformat(value["checked_at"].replace("Z", "+00:00"))
            if stamp.tzinfo is None or stamp.utcoffset() != dt.timedelta(0):
                raise ValueError("Checkpoint timestamp must include UTC timezone")
            age = (dt.datetime.fromisoformat(now) - stamp).total_seconds()
            status = value["status"]
            if not isinstance(status, str) or status not in ("checked_no_change", "changed_verified", "partial", "blocked"):
                raise ValueError("Invalid domain status")
            checkpoints.append({"domain": domain, "status": status, "age_seconds": age,
                                "fresh": 0 <= age <= 7200})
        except (OSError, ValueError, KeyError, TypeError):
            checkpoints.append({"domain": domain, "status": "unknown", "fresh": False})
    failed = any(c["status"] == "failed" for c in checks)
    gaps = any(c["status"] == "blocked" for c in checks) or any(
        not c["fresh"] or c["status"] in ("partial", "blocked", "unknown") for c in checkpoints)
    status = "blocked" if failed else "partial" if gaps else "checked_no_change"
    previous_path = root / PATH
    try:
        previous = json.loads(previous_path.read_text()) if previous_path.exists() else {}
        if not isinstance(previous, dict):
            raise ValueError("Previous checkpoint must be an object")
        streak = previous.get("consecutive_failed_checks", 0)
        if type(streak) is not int or streak < 0:
            raise ValueError("Invalid failure counter")
    except (OSError, ValueError):
        raise ValueError("Previous runtime checkpoint invalid; preserve it for reconciliation") from None
    return {"schema_version": 1, "repository": repo, "checked_at": now, "inspected_revision": revision,
            "execution": "github_actions", "owner": owner, "status": status, "checks": checks,
            "domain_checkpoints": checkpoints, "workflow_run": run_url,
            "consecutive_failed_checks": streak + 1 if failed else 0,
            "previous_checked_at": previous.get("checked_at"),
            "last_passing_checks_revision": previous.get("last_passing_checks_revision") if failed or any(
                c["status"] == "blocked" for c in checks) else revision,
            "graph": {"inspect": "passed", "verify": status, "publish": "verify_in_workflow_log"},
            "lessons": ["A recent heartbeat does not establish source freshness or product correctness.",
                        "Missing, stale or blocked domain checkpoints cannot produce a healthy status."],
            "next_task": "Repair failed checks, then recover missing/stale domain checkpoints." if failed or gaps
                         else "Resume the domain backlog and verify upstream freshness.",
            "limits": {"live_source_checks": "domain_agent", "automatic_code_repair": False,
                       "publication_receipt": "workflow log contains verified commit; this candidate has no self-referential receipt"}}


def publish(repo, token, branch, report, client=api):
    validate_repo(repo)
    if not token:
        raise ValueError("Missing publishing credential")
    # Constrain writes to this workflow's one operational file; use current blob SHA.
    from urllib.parse import quote
    suffix = "/contents/" + PATH
    try:
        existing = client(repo, token, suffix + "?ref=" + quote(branch, safe=""))
    except RuntimeError as exc:
        if str(exc) != "GitHub GET failed: HTTP 404":
            raise
        existing = None
    content = (json.dumps(report, sort_keys=True, indent=2) + "\n").encode()
    body = {"message": "Record hourly repository verification", "branch": branch,
            "content": base64.b64encode(content).decode()}
    if existing:
        body["sha"] = existing["sha"]
    result = client(repo, token, suffix, "PUT", body)
    commit = result["commit"]["sha"]
    actual = client(repo, token, suffix + "?ref=" + commit)
    if base64.b64decode(actual["content"]) != content:
        raise RuntimeError("Published bytes differ from checked report")
    print("VERIFIED_PUBLICATION https://github.com/" + repo + "/commit/" + commit)
    return commit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    repo = os.environ["GITHUB_REPOSITORY"]
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    run_url = "https://github.com/" + repo + "/actions/runs/" + os.environ.get("GITHUB_RUN_ID", "local")
    report = build_report(repo, revision, Path.cwd(), run_url)
    candidate = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "hourly-report.json"
    candidate.write_text(json.dumps(report, indent=2) + "\n")
    if args.publish:
        # Refuse manual dispatch on a feature branch.
        branch = os.environ["DEFAULT_BRANCH"]
        if os.environ.get("GITHUB_REF_NAME") != branch:
            raise ValueError("Publish only from default branch")
        publish(repo, os.environ.get("GITHUB_TOKEN", ""), branch, report)
    print("CHECK_STATUS " + report["status"])
    return 1 if report["status"] == "blocked" else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, RuntimeError, KeyError, OSError) as error:
        print("AGENT_BLOCKED " + str(error), file=sys.stderr)
        raise SystemExit(2)
