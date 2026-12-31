"""Check the saved 42-assignment evidence offline. Optional macOS code replay."""
import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from collections import Counter
from pathlib import Path

from judges import score

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT.parents[3] / "docs/labs/episodes"
CASES = ROOT / "attempts"
EXTRA = ROOT / "review/extra.mjs"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay(folder, record, grading):
    # Only the copies can change. Give the submissions no write or network access.
    scratch = ROOT / "private"
    scratch.mkdir(mode=0o700, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as directory:
        workspace = Path(directory) / "copy"
        episode = record["episode"]
        shutil.copytree(FIXTURES / episode, workspace)
        env = {"PATH": os.environ["PATH"], "GIT_CEILING_DIRECTORIES": directory}

        def check(*args):
            command = [
                "/usr/bin/sandbox-exec", "-p",
                '(version 1) (allow default) (deny file-write*) (deny network*) '
                '(allow file-write* (literal "/dev/null"))',
                "node", *args,
            ]
            p = subprocess.run(command, cwd=workspace, env=env, capture_output=True,
                               text=True, timeout=12)
            assert p.returncode in (0, 1), p.stderr
            return json.loads(p.stdout)

        assert check("check.mjs") == read(folder / "initial.json")
        subprocess.run(["git", "apply", "--no-index", "--whitespace=nowarn",
                        str(folder / "solution.patch")], cwd=workspace, env=env,
                       timeout=10, check=True)
        assert all(digest(workspace / f) == d for f, d in record["changes"].items())
        assert check("check.mjs") == grading["public"]
        assert check(str(EXTRA), episode, str(workspace)) == grading["extra"]


def verify_case(assignment, run_code):
    name = assignment["id"]
    folder = CASES / name
    record = read(folder / "run.json")
    assert all(record[k] == v for k, v in assignment.items())
    assert record["status"] == "completed"
    grading = read(folder / "evaluation.json")
    assert grading["verdict"] == record["verdict"]
    steps = record["invocations"]
    journal = [json.loads(row) for row in (folder / "events.jsonl").read_text().splitlines()]
    assert sum(step["event_count"] for step in steps) == len(journal)
    assert sum(row[1] == "turn.completed" for row in journal) == record["cli_turns_completed"]
    assert all(digest(folder / (s["stage"] + ".md")) == s["prompt_sha256"] for s in steps)
    assert round(sum(s["elapsed_s"] for s in steps), 3) == record["wall_s"]
    for key, value in record["tokens"].items():
        assert value == sum(u[key] for s in steps for u in s["usage"])
    if name[0] in "DME":
        assert grading["extra_check_sha256"] == digest(EXTRA)
        ok = (grading["public"]["failed"] == 0 and grading["edits_allowed"]
              and grading["extra"]["passed"] == grading["extra"]["total"] == 12)
        assert ok == (grading["verdict"] == "pass")
        if run_code:
            replay(folder, record, grading)
    elif name[0] == "H":
        ids = [row[2] for row in journal if row[1] == "thread.started"]
        assert len(ids) == 2 and (ids[0] == ids[1]) == name.startswith("H-full-")
        assert set(grading["criteria"]) == {f"C{i}" for i in range(1, 7)}
        ok = all(c["pass"] for c in grading["criteria"].values())
        assert ok == (grading["verdict"] == "pass")
        for path, sha in record["changes"].items():
            assert digest(folder / Path(path).name) == sha
    else:
        assert name.startswith("J-")
        reference = read(ROOT / "review/reference.json")[name[-1]]
        marks = {c["id"]: c["value"] for c in read(folder / "answer.json")["criteria"]}
        assert grading["criteria_agree"] == sum(marks[k] == v for k, v in reference.items())
        assert (marks == reference) == (grading["verdict"] == "match")
    return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true",
                        help="Apply and test the 24 saved patches on macOS with Node and Git")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use Python without -O for integrity checks")
    for row in (ROOT / "SHA256SUMS").read_text().splitlines():
        sha, path = row.split("  ", 1)
        assert digest(ROOT / path) == sha, path
    plan = read(ROOT / "plan.json")
    assert digest(ROOT / "protocol.md") == plan["protocol_sha256"]
    assert all(digest(FIXTURES / p) == sha for p, sha in plan["inputs"].items())
    assignments = plan["assignments"]
    assert len({a["id"] for a in assignments}) == 42
    assert Counter(a["id"][0] for a in assignments) == {"D": 6, "M": 9, "E": 9, "H": 6, "J": 12}
    assert {p.parent.name for p in CASES.glob("*/run.json")} == {a["id"] for a in assignments}
    reference = read(FIXTURES / "judge-calibration/reference-evaluation.json")
    key = {c["candidate"][-1]: c["criteria"] for c in reference["cases"]}
    assert read(ROOT / "review/reference.json") == key
    assert score(key) == read(ROOT / "review/agreement.json")
    with (ROOT / "results.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 42
    for assignment, row in zip(assignments, rows, strict=True):
        record = verify_case(assignment, args.replay)
        for field in ("id", "model", "effort", "verdict", "wall_s"):
            assert str(record[field]) == row[field], (assignment["id"], field)
        for field in ("input_tokens", "cached_input_tokens", "output_tokens"):
            assert int(row[field]) == record["tokens"][field]
    print("Verified 42 assignments and recorded evaluations.")
    if args.replay:
        print("Reproduced all 24 initial, public and independent code checks.")


if __name__ == "__main__":
    main()
