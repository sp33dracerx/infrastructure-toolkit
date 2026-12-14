"""Offline prerequisite/evidence bookkeeping, never equipment authorization. MIT."""
import argparse
import heapq
import json
import re
import sys

ID = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")
MAX_TASKS = 10000
MAX_EDGES = 100000
MAX_INPUT_BYTES = 4 * 1024 * 1024


def _identifier(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def evaluate(plan):
    """Validate a DAG and derive statuses without opening evidence references."""
    if not isinstance(plan, dict) or set(plan) != {"tasks"}:
        raise ValueError("plan must contain exactly tasks")
    tasks = plan["tasks"]
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= MAX_TASKS:
        raise ValueError("tasks must be a list of 1..10000 records")
    by_id = {}
    edges = 0
    for task in tasks:
        if not isinstance(task, dict) or set(task) != {"id", "status", "requires", "evidence"}:
            raise ValueError("task fields must be id, status, requires, evidence")
        key = task["id"]
        if not _identifier(key) or key in by_id:
            raise ValueError("invalid or duplicate task id")
        status = task["status"]
        if not isinstance(status, str) or status not in ("pass", "fail", "unknown"):
            raise ValueError("status must be pass, fail or unknown")
        requires = task["requires"]
        if not isinstance(requires, list) or not all(_identifier(x) for x in requires):
            raise ValueError("requires must be a list of task ids")
        if len(set(requires)) != len(requires) or key in requires:
            raise ValueError("duplicate or self prerequisite")
        edges += len(requires)
        if edges > MAX_EDGES:
            raise ValueError("more than 100000 prerequisite edges")
        evidence = task["evidence"]
        if not isinstance(evidence, list) or len(evidence) > 100:
            raise ValueError("evidence must be a list of at most 100 references")
        if not all(isinstance(x, str) and 1 <= len(x) <= 2048 and x.strip() == x
                   and x.strip() and not any(ord(c) < 32 or ord(c) == 127 for c in x)
                   for x in evidence):
            raise ValueError("evidence references must be nonblank text without control characters")
        if len(set(evidence)) != len(evidence):
            raise ValueError("duplicate evidence reference")
        by_id[key] = task

    children = {key: [] for key in by_id}
    pending = {}
    for key, task in by_id.items():
        pending[key] = len(task["requires"])
        for prerequisite in task["requires"]:
            if prerequisite not in by_id:
                raise ValueError("missing prerequisite: " + prerequisite)
            children[prerequisite].append(key)
    queue = [key for key in by_id if pending[key] == 0]
    heapq.heapify(queue)
    order = []
    while queue:
        key = heapq.heappop(queue)
        order.append(key)
        for child in children[key]:
            pending[child] -= 1
            if pending[child] == 0:
                heapq.heappush(queue, child)
    if len(order) != len(tasks):
        raise ValueError("prerequisite cycle detected; no partial evaluation produced")

    effective = {}
    rows = []
    counts = dict.fromkeys(("pass", "fail", "unknown", "blocked"), 0)
    for key in order:
        task = by_id[key]
        blocked = sorted(x for x in task["requires"] if effective[x] != "pass")
        reasons = []
        if task["status"] == "fail":
            reasons.append("reported_fail")
        if blocked:
            reasons.append("unresolved_prerequisites")
        if not task["evidence"]:
            reasons.append("missing_evidence")
        if task["status"] == "unknown":
            reasons.append("reported_unknown")
        # Never hide a reported failure behind prerequisite or evidence gaps.
        state = ("fail" if task["status"] == "fail" else "blocked" if blocked
                 else "pass" if task["status"] == "pass" and task["evidence"] else "unknown")
        effective[key] = state
        counts[state] += 1
        rows.append({"id": key, "reported_status": task["status"], "effective_status": state,
                     "prerequisites_satisfied": not blocked, "blocked_by": blocked,
                     "evidence": sorted(task["evidence"]), "reasons": reasons})
    return {"tasks": rows, "counts": counts,
            "all_declared_tasks_pass": counts["pass"] == len(tasks),
            "evidence_contents_verified": False, "equipment_authorization": "none"}


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON field: " + key)
        obj[key] = value
    return obj


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", help="UTF-8 JSON plan file (maximum 4 MiB)")
    args = parser.parse_args(argv)
    try:
        with open(args.plan, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("plan exceeds 4 MiB")
        plan = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
        result = evaluate(plan)
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, "error: " + str(exc) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result["all_declared_tasks_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
