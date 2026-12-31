"""Independent offline scoring of the archived follow-up assignments."""
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCORERS = {name: HERE / f"{name}.mjs" for name in ("independent", "coupled")}
POLICY = ('(version 1) (allow default) (deny file-write*) (deny network*) '
          '(allow file-write* (literal "/dev/null"))')


def migration(workspace, record, answer):
    scorer = SCORERS[record["task"]]
    command = ["/usr/bin/sandbox-exec", "-p", POLICY, "node", "--permission",
               "--allow-fs-read=./src", "--disallow-code-generation-from-strings", str(scorer)]
    process = subprocess.run(command, cwd=workspace, text=True, capture_output=True,
                             env={"PATH": os.environ["PATH"]}, timeout=35)
    if process.returncode not in (0, 1) or not process.stdout:
        raise RuntimeError(f"{scorer.name} did not return a score")
    result = json.loads(process.stdout)
    sources = {p for p in record["inputs"] if p.startswith("src/") and p.endswith(".mjs")}
    edits_ok = len(sources) == 8 and set(record["changed"]) <= sources
    count = record["workers"]
    team = record["workers_started"] == record["workers_completed"] == count
    edits = answer.get("integration_edits") if isinstance(answer, dict) else None
    if not isinstance(edits, list) or not all(isinstance(p, str) and p in sources for p in edits):
        edits = None
    passed = edits_ok and result["passed"] == result["total"] > 0
    result.update(edits_allowed=edits_ok, team_verified=team, reported_lead_edits=edits,
                  verdict="pass" if passed else "fail")
    return result


def evaluate(folder, workspace, record):
    path = folder / "answer.json"
    answer = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    family = record["id"][0]
    if family == "D":
        return migration(workspace, record, answer)
    if family == "F":
        from recovery import assess
        return assess(record, answer, workspace, folder)
    if family == "R":
        from reviews import assess
        score = assess(record["case"], answer)
    elif family == "H":
        from history import assess
        score = assess(record["case"], answer)
    else:
        raise ValueError("Unknown family")
    score["inline_only"] = not record["changed"] and record["command_count"] == 0
    if not score["inline_only"]:
        score["verdict"] = "fail"
    return score
