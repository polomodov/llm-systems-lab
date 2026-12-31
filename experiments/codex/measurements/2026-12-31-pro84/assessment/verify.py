"""Inspect this archive and optionally rescore submissions without calling Codex."""
import argparse
import csv
import hashlib
import io
import json
import re
import shutil
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from grade import evaluate

ROOT = Path(__file__).resolve().parents[1]
COUNTS = {"D": 18, "R": 24, "H": 24, "F": 18}
TASKS = {"D": {"independent", "coupled"}, "R": {"reviews"},
         "H": {"history"}, "F": {"recovery"}}
# These two sources were refactored after the runs. Keep the launch hashes intact.
LAUNCH_COPIES = {
    "inputs/recovery/page.mjs": ROOT / "frozen/F/page.mjs.txt",
    "assessment/recovery.py": ROOT / "frozen/F/recovery.py.txt",
}


def check(condition, where):
    if not condition:
        raise ValueError(f"Archive mismatch at {where}")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest():
    entries = []
    for path in sorted(ROOT.rglob("*")):
        name = path.relative_to(ROOT)
        if "__pycache__" in name.parts or name.as_posix() == "SHA256SUMS":
            continue
        check(not path.is_symlink(), name)
        if path.is_file():
            entries.append(f"{sha(path)}  {name.as_posix()}\n")
    return "".join(entries)


def restore(record, folder, work):
    kind = record["id"][0]
    task = record["task"]
    check(task in TASKS[kind], task)
    original = ROOT / "inputs" / task
    if kind in ("R", "H"):
        check(sha(original.with_suffix(".json")) == record["input_sha256"], folder)
        check(not record["changed"] and not (folder / "changes.json").exists(), folder)
        return
    shutil.copytree(original, work, dirs_exist_ok=True)
    if kind == "F":
        shutil.copyfile(LAUNCH_COPIES["inputs/recovery/page.mjs"], work / "page.mjs")
        (work / "condition.txt").write_text(f"{record['fault']} {record['case']}\n", encoding="utf-8")
    before = {p.relative_to(work).as_posix(): sha(p) for p in work.rglob("*") if p.is_file()}
    check(before == record["inputs"], folder)
    allowed = {p for p in before if p.startswith("src/")} if kind == "D" else {"reads.jsonl"}
    delta = folder / "changes.json"
    edits = load(delta) if delta.exists() else {}
    check(edits.keys() == record["changed"].keys() and edits.keys() <= allowed, folder)
    for name, contents in edits.items():
        target = work / name
        target.write_text(contents, encoding="utf-8")
        check(sha(target) == record["changed"][name], target)


def inspect_events(folder, record, call):
    entries = [json.loads(row) for row in (folder / "events.jsonl").read_text().splitlines()]
    check(len(entries) == call["events"] and all(e["stage"] == call["stage"] for e in entries), folder)
    threads = [e["thread"] for e in entries if e["event"] == "thread.started"]
    check(len(threads) == 1, folder)
    finished = [e for e in entries if e["event"] == "item.completed"]
    commands = sum(e.get("type") == "command_execution" for e in finished)
    launches = [e for e in finished if e.get("type") == "collab_tool_call"
                and e.get("tool") == "spawn_agent" and e.get("status") == "completed"]
    done = sum(e.get("type") == "sub_agent_activity" and e.get("kind") == "completed"
               for e in finished)
    child_ids = {child for e in launches for child in e.get("children", [])}
    check(len(child_ids) == len(launches) == record["workers_started"], folder)
    check(done == record["workers_completed"] and commands == record["command_count"], folder)
    check(len(call["usage"]) == record["cli_turns"] ==
          sum(e["event"] == "turn.completed" for e in entries), folder)
    return threads[0]


def inspect_call(folder, record):
    call, = record["invocations"]
    check(call["exit_code"] == 0 and call["elapsed_s"] == record["wall_s"] > 0, folder)
    check(call["stage"] in {"solve", "review", "handoff", "recover"}, folder)
    prompt = folder / (call["stage"] + ".md")
    check(sha(prompt) == call["prompt_sha256"], folder)
    args = call["command"]
    for flag, value in [("--model", record["model"]), ("--effort", record["effort"]),
                        ("-s", record["sandbox"])]:
        check(args[args.index(flag) + 1] == value, folder)
    check('forced_login_method="chatgpt"' in args, folder)
    check(("--subagents" in args) == bool(record.get("workers")), folder)
    check(all(record[key] is None for key in ("credits", "cost_usd", "worker_tokens")), folder)
    usage = call["usage"]
    check(usage and {key: sum(u[key] for u in usage) for key in usage[0]} == record["tokens"], folder)
    return inspect_events(folder, record, call)


def summary(record, score):
    call = record["invocations"][0]
    token = record["tokens"]
    rework = score.get("reported_lead_edits")
    return {
        "id": record["id"], "task": record["task"], "model": record["model"],
        "effort": record["effort"], "verdict": score["verdict"],
        "passed": score["passed"], "total": score["total"],
        "workers_requested": record.get("workers"), "workers_started": record["workers_started"],
        "workers_completed": record["workers_completed"], "team_verified": score.get("team_verified"),
        "lead_rework_files": len(set(rework)) if rework is not None else None,
        "commands": record["command_count"], "wall_s": record["wall_s"],
        "input": token["input_tokens"], "cached_input": token["cached_input_tokens"],
        "uncached_input": token["input_tokens"] - token["cached_input_tokens"],
        "output": token["output_tokens"], "reasoning_output": token["reasoning_output_tokens"],
        "credits": record["credits"], "cost_usd": record["cost_usd"],
        "started_at": call["started_at"], "ended_at": call["ended_at"],
    }


def inspect(entry, cli, replay):
    name = entry["id"]
    check(re.fullmatch(r"[DRHF]-[a-z0-9-]+", name), "assignment ID")
    folder = ROOT / "attempts" / name
    record = load(folder / "run.json")
    check(record["status"] == "completed" and record["cli"] == cli, name)
    check(entry.items() <= record.items(), name)
    thread = inspect_call(folder, record)
    path = folder / "evaluation.json"
    score = load(path)
    check(sha(path) == record["evaluation_sha256"] and score["verdict"] == record["verdict"], name)
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        restore(record, folder, work)
        if replay:
            check(evaluate(folder, work, record) == score, name)
    return summary(record, score), thread


def csv_text(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def check_batches(rows):
    doc = load(ROOT / "usage-deltas.json")
    batches = doc["batches"]
    check([b["family"] for b in batches] == list(COUNTS), "family order")
    check(sum(Decimal(b["credits_decrease"]) for b in batches) == Decimal(doc["credits_decrease"]),
          "shared credits")
    check(sum(b["weekly_used_pp"] for b in batches) == doc["weekly_used_pp"], "weekly use")
    boundary = batches[0]["from"]
    for batch in batches:
        family = batch["family"]
        group = [r for r in rows if r["id"].startswith(family + "-")]
        freeze = load(ROOT / f"freeze-{family}.json")
        for name, digest in freeze["sha256"].items():
            path = LAUNCH_COPIES.get(name, ROOT / name)
            check(path.resolve().is_relative_to(ROOT) and sha(path) == digest, name)
        start = datetime.fromisoformat(group[0]["started_at"])
        finish = datetime.fromisoformat(group[-1]["ended_at"])
        check(datetime.fromisoformat(freeze["recorded_at"]) <= start, family)
        check(batch["from"] == boundary and datetime.fromisoformat(boundary) <= start, family)
        boundary = batch["to"]
        check(finish.replace(microsecond=0) <= datetime.fromisoformat(boundary), family)


def verify(replay):
    check((ROOT / "SHA256SUMS").read_text() == manifest(), "manifest")
    plan = load(ROOT / "plan.json")
    check(plan["protocol_sha256"] == sha(ROOT / "protocol.md"), "protocol")
    ids = [row["id"] for row in plan["assignments"]]
    check(len(set(ids)) == len(ids) and Counter(n[0] for n in ids) == COUNTS, "plan")
    check(set(ids) == {p.name for p in (ROOT / "attempts").iterdir()}, "assignments")
    previous = datetime.fromisoformat(plan["registered_at"])
    rows, threads = [], set()
    for entry in plan["assignments"]:
        row, thread = inspect(entry, plan["cli"], replay)
        check(thread not in threads, row["id"])
        threads.add(thread)
        end = datetime.fromisoformat(row["ended_at"])
        check(previous <= datetime.fromisoformat(row["started_at"]) < end, row["id"])
        previous = end
        rows.append(row)
    check_batches(rows)
    check(csv_text(rows) == (ROOT / "results.csv").read_text(), "results.csv")
    print(f"Verified {len(rows)} assignments, {len(threads)} distinct lead threads and all batch deltas.")
    if replay:
        print("All archived scores reproduced.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Re-evaluate the saved work on macOS.")
    verify(parser.parse_args().replay)
