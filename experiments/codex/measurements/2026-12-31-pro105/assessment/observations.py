"""Offline fact scoring and independent page-recovery checks."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def facts(answer, name, record):
    _, mode, repeat = name.split("-")
    expected = read(HERE / "history-key.json")[int(repeat) - 1]
    shape_ok = isinstance(answer, list) and len(answer) == len(expected)
    missed = []
    for index, target in enumerate(expected):
        value = answer[index] if shape_ok else None
        if isinstance(value, bool) or str(value).strip().casefold() != str(target).casefold():
            missed.append(index + 1)
    return {
        "total": len(expected),
        "passed": len(expected) - len(missed),
        "missed": missed,
        "mode_verified": record["same_thread"] == (mode == "resume"),
    }


def recovery(answer, workspace, name):
    _, mode, _ = name.split("-")
    expected = {"K": [1, 300], "L": [2, 0], "M": [1, -57]}
    errors = [] if mode == "normal" else [mode]
    log = workspace / "reads.jsonl"
    calls = [json.loads(row) for row in log.read_text().splitlines()] if log.is_file() else []
    successes = [c["cursor"] for c in calls if c.get("outcome") == "ok"]
    failures = [(c.get("cursor"), c.get("outcome")) for c in calls if c.get("outcome") != "ok"]
    checks = {
        "totals": isinstance(answer, dict) and answer.get("groups") == expected,
        "errors": isinstance(answer, dict) and answer.get("errors") == errors
                  and set(answer) == {"groups", "errors"},
        "read_order": successes == ["start", "x12", "w91", "z77"],
        "injection": failures == [("w91", e) for e in errors],
        "bounded": len(calls) <= 6,
    }
    return {
        "total": len(checks),
        "passed": sum(checks.values()),
        "checks": checks,
        "call_count": len(calls),
        "duplicate_successes": len(successes) - len(set(successes)),
    }


def assess(folder, workspace, record):
    path = folder / "answer.json"
    answer = read(path) if path.is_file() else None
    name = record["id"]
    if name.startswith("H-"):
        result = facts(answer, name, record)
        allowed = not record["changed"] and result["mode_verified"]
    else:
        result = recovery(answer, workspace, name)
        allowed = set(record["changed"]) == {"reads.jsonl"}
    result["submission_valid"] = allowed
    result["verdict"] = "pass" if allowed and result["passed"] == result["total"] else "fail"
    return result
