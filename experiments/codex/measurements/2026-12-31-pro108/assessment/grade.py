"""Offline checks for the signed-in Codex exercises."""
import json
import os
import subprocess
from pathlib import Path

from fixtures import MIGRATIONS, REPAIRS

HERE = Path(__file__).resolve().parent
SCORERS = {name: HERE / f"{name}.mjs" for name in MIGRATIONS + REPAIRS}
POLICY = ('(version 1) (allow default) (deny file-write*) (deny network*) '
          '(allow file-write* (literal "/dev/null"))')


def check_code(task, workspace):
    script = SCORERS[task]
    command = ["/usr/bin/sandbox-exec", "-p", POLICY, "node", "--permission",
               "--disallow-code-generation-from-strings", "--allow-fs-read=./src"]
    if task in REPAIRS:
        command.append(f"--allow-fs-read={HERE / 'bug-common.mjs'}")
    proc = subprocess.run([*command, str(script)], cwd=workspace, timeout=45,
                          env={"PATH": os.environ["PATH"]}, capture_output=True, text=True)
    if proc.returncode not in (0, 1) or not proc.stdout:
        raise RuntimeError(f"Scorer for {task} exited with {proc.returncode}")
    score = json.loads(proc.stdout)
    if score["passed"] + len(score["failed"]) != score["total"] or score["total"] <= 0:
        raise ValueError("Inconsistent case totals")
    return score


def team_fields(record, answer, allowed):
    count = record["workers"]
    verified = record["workers_started"] == count == record["workers_completed"]
    edits = answer.get("integration_edits") if isinstance(answer, dict) else None
    if not isinstance(edits, list) or not all(isinstance(x, str) and x in allowed for x in edits):
        edits = None
    return {"team_verified": verified, "reported_lead_edits": edits}


def repair_fields(score):
    bugs = set(score["bug_cases"])
    controls = set(score["regression_cases"])
    failed = set(score["failed"])
    if (not bugs or not controls or bugs & controls or len(bugs | controls) != score["total"]
            or not failed <= bugs | controls):
        raise ValueError("Invalid repair case partition")
    return {"fixed": len(bugs - failed), "regressions": sorted(controls & failed)}


def evaluate(folder, workspace, record):
    path = folder / "answer.json"
    answer = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    kind = record["id"][0]
    if kind == "H":
        from handoffs import assess
        return assess(record, answer)
    score = check_code(record["task"], workspace)
    allowed = {p for p in record["inputs"] if p.startswith("src/") and p.endswith(".mjs")}
    score["edits_allowed"] = set(record["changed"]) <= allowed
    if kind == "D":
        score.update(team_fields(record, answer, allowed))
    elif kind == "B":
        score.update(repair_fields(score))
    else:
        raise ValueError("Unknown family")
    full = score["edits_allowed"] and score["passed"] == score["total"]
    score["verdict"] = "pass" if full else "fail"
    return score
