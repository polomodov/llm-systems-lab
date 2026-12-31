"""Grade archived signed-in exercises outside each solver. No model requests."""
import json
import os
import re
import subprocess
from pathlib import Path

from mutation import evaluate_suite

HERE = Path(__file__).resolve().parent
POLICY = ('(version 1) (allow default) (deny file-write*) (deny network*) '
          '(allow file-write* (literal "/dev/null"))')
SANDBOX = ["/usr/bin/sandbox-exec", "-p", POLICY]


def node(workspace, script, *args, payload=None):
    command = [*SANDBOX, "node", str(HERE / script), *args]
    result = subprocess.run(command, input=payload, cwd=workspace, text=True, capture_output=True,
                            env={"PATH": os.environ["PATH"]}, timeout=35)
    if result.returncode not in (0, 1) or not result.stdout:
        raise RuntimeError(f"{script} failed to emit a score, exit {result.returncode}")
    return json.loads(result.stdout)


def evaluate(folder, workspace, record):
    name = record["id"]
    kind, task = name[0], record["task"]
    answer = folder / "answer.json"
    files = set(record["changed"])
    if kind == "R":
        if files or not answer.exists():
            return {"verdict": "fail", "correct": False, "reason": "invalid submission"}
        return node(workspace, "review.mjs", name[-2:], payload=answer.read_text(encoding="utf-8"))
    if kind in "HF":
        from observations import assess
        return assess(folder, workspace, record)
    if kind == "T":
        edits_ok = files == {"test.mjs"}
        result = evaluate_suite(workspace, record, SANDBOX)
    else:
        edits_ok = all(re.fullmatch(r"src/[^/]+\.mjs", path) for path in files)
        if kind == "D":
            edits_ok = edits_ok and files.issubset(record["inputs"])
        result = node(workspace, task + ".mjs", str(workspace))
    result["edits_allowed"] = edits_ok
    # Keep the technical score distinct from compliance with the assigned team size.
    if kind == "D":
        k = int(name.split("-")[1])
        result["team_verified"] = record["workers_started"] == record["workers_completed"] == k
    passed = edits_ok and result["passed"] == result["total"] and result["total"] > 0
    result["verdict"] = "pass" if passed else "fail"
    return result
