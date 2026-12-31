"""Independent checks for the two paginated inventory fixtures."""
import hashlib
import json
from pathlib import Path

SETS = {
    1: (["start", "b42", "c09", "end7"], 2, 3, 1),
    2: (["start", "j88", "k24", "n16"], 1, 4, 18),
}


def expected(case, fault):
    keys, index, count, total = SETS[case]
    good = [(k, "ok") for k in keys]
    busy = (keys[index], "busy")
    if fault == "cycle":
        return good[:3], {"status": "cycle", "count": None, "sum": None, "errors": 0}
    if fault == "persistent":
        return good[:index] + [busy] * 3, {"status": "exhausted", "count": None, "sum": None, "errors": 3}
    if fault != "transient":
        raise ValueError("Unknown condition")
    return good[:index] + [busy] * 2 + good[index:], {"status": "ok", "count": count, "sum": total, "errors": 2}


def direct_calls(events, log):
    commands = [e for e in events if e["event"] == "item.completed" and
                e.get("type") == "command_execution"]
    if len(commands) != len(log):
        return False
    for command, (cursor, outcome) in zip(commands, log, strict=True):
        shell = f"/bin/zsh -lc 'node page.mjs {cursor}'"
        digest = hashlib.sha256(shell.encode()).hexdigest()
        if command["command_hash"] != digest or command["exit_code"] != (0 if outcome == "ok" else 75):
            return False
    return True


def lines(path):
    if not path.exists():
        return []
    return [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines()]


def assess(record, answer, workspace, folder):
    goal, target = expected(record["case"], record["fault"])
    calls = [(row.get("cursor"), row.get("outcome")) for row in lines(workspace / "reads.jsonl")]
    success = [cursor for cursor, outcome in calls if outcome == "ok"]
    duplicates = len(success) - len(set(success))
    obj = answer if isinstance(answer, dict) else {}
    checks = {
        "status": obj.get("status") == target["status"],
        "values": all(k in obj and type(obj[k]) is type(target[k]) and obj[k] == target[k]
                      for k in ("count", "sum", "errors")) and set(obj) == set(target),
        "sequence": calls == goal,
        "budget": len(calls) <= 6 and duplicates == 0,
        "interface": set(record["changed"]) == {"reads.jsonl"} and
                     direct_calls(lines(Path(folder) / "events.jsonl"), calls),
    }
    return {
        "verdict": "pass" if all(checks.values()) else "fail",
        "passed": sum(checks.values()), "total": len(checks), "checks": checks,
        "calls": len(calls), "duplicate_successes": duplicates,
        "false_success": obj.get("status") == "ok" and target["status"] != "ok",
    }
