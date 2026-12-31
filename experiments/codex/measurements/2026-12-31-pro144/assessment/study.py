"""Build solver workspaces and evaluate saved answers offline."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from schedule import TASKS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PREVIOUS = ROOT.parent / "2026-12-31-pro108"
sys.path.append(str(PREVIOUS / "assessment"))
import fixtures
import grade as prior

REPAIRS = tuple(f"bug{i}" for i in range(1, 7))


def populate(work, record):
    task = record["task"]
    if task in TASKS:
        fixtures.populate(work, record)
    elif task in REPAIRS:
        shutil.copytree(ROOT / "inputs" / task, work, dirs_exist_ok=True)
    else:
        raise ValueError("Expected a file exercise")


def repair_score(task, work):
    if task not in REPAIRS:
        raise ValueError("Unknown repair exercise")
    helper = PREVIOUS / "assessment/bug-common.mjs"
    cmd = ["/usr/bin/sandbox-exec", "-p", prior.POLICY, "node", "--permission",
           "--disallow-code-generation-from-strings", "--allow-fs-read=./src",
           f"--allow-fs-read={helper}", str(HERE / f"{task}.mjs")]
    proc = subprocess.run(cmd, cwd=work, timeout=45, env={"PATH": os.environ["PATH"]},
                          capture_output=True, text=True)
    if not proc.stdout or proc.returncode not in (0, 1):
        raise RuntimeError(f"{task} assessment failed to run")
    score = json.loads(proc.stdout)
    if score["passed"] + len(score["failed"]) != score["total"]:
        raise ValueError("Invalid repair counts")
    score.update(prior.repair_fields(score))
    return score


def evaluate(folder, work, record):
    kind = record["id"][0]
    if kind == "D":
        return prior.evaluate(folder, work, record)
    if kind == "B":
        score = repair_score(record["task"], work)
        allowed = {p for p in record["inputs"] if p.startswith("src/") and p.endswith(".mjs")}
        score["edits_allowed"] = set(record["changed"]) <= allowed
        score["verdict"] = "pass" if score["edits_allowed"] and not score["failed"] else "fail"
        return score
    if kind == "R":
        from reviews import assess
    elif kind == "H":
        from names import assess
    else:
        raise ValueError("Unknown assignment")
    answer = folder / "answer.json"
    return assess(record, json.loads(answer.read_text(encoding="utf-8")) if answer.is_file() else None)
