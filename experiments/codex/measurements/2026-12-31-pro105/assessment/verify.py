"""Check the fixed archive or rescore saved submissions. No model calls."""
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
FAMILIES = {"R": 30, "D": 9, "M": 27, "E": 12, "H": 9, "F": 9, "T": 9}


def require(ok, label):
    if not ok:
        raise ValueError(f"Inconsistent evidence in {label}")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def manifest():
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if str(rel) == "SHA256SUMS" or "__pycache__" in rel.parts:
            continue
        require(not path.is_symlink(), rel)
        if path.is_file():
            yield f"{digest(path.read_bytes())}  {rel.as_posix()}\n"


def inputs(record, folder, work):
    name = record["id"]
    source = ROOT / "inputs" / record["task"]
    if name[0] in "RH":
        require(digest(source.with_suffix(".json").read_bytes()) == record["input_sha256"], name)
    else:
        shutil.copytree(source, work, dirs_exist_ok=True)
        if name[0] == "F":
            (work / "condition.txt").write_text(name.split("-")[1] + "\n")
        hashes = {str(p.relative_to(work)): digest(p.read_bytes())
                  for p in work.rglob("*") if p.is_file()}
        require(hashes == record["inputs"], name)
    delta = folder / "changes.json"
    files = read(delta) if delta.is_file() else {}
    require(files.keys() == record["changed"].keys(), name)
    for path, data in files.items():
        require(re.fullmatch(r"src/[\w.-]+\.mjs|test\.mjs|reads\.jsonl", path), name)
        expected = record["changed"][path]
        target = work / path
        if data is None:
            require(expected is None, name)
            target.unlink()
        else:
            require(digest(data.encode()) == expected, name)
            target.write_text(data, encoding="utf-8")


def check_invocation(inv, folder, record, events):
    stage = inv["stage"]
    prompt = folder / (stage + ".md")
    require(digest(prompt.read_bytes()) == inv["prompt_sha256"], prompt)
    require(inv["exit_code"] == 0 and inv["elapsed_s"] > 0, prompt)
    require(len(events) == inv["events"], prompt)
    require(len(inv["usage"]) == sum(e["event"] == "turn.completed" for e in events), prompt)
    command = inv["command"]
    require('forced_login_method="chatgpt"' in command, prompt)
    for flag, key in [("--model", "model"), ("--effort", "effort"), ("-s", "sandbox")]:
        require(command[command.index(flag) + 1] == record[key], prompt)


def telemetry(folder, record):
    name = record["id"]
    calls = record["invocations"]
    events = [json.loads(line) for line in (folder / "events.jsonl").read_text().splitlines()]
    require(len(calls) == (2 if name.startswith("H-") else 1), name)
    for inv in calls:
        check_invocation(inv, folder, record, [e for e in events if e["stage"] == inv["stage"]])
    require(len(events) == sum(v["events"] for v in calls), name)
    require(round(sum(v["elapsed_s"] for v in calls), 3) == record["wall_s"], name)
    usage = [u for inv in calls for u in inv["usage"]]
    require(len(usage) == record["cli_turns"] and usage, name)
    totals = {k: sum(u[k] for u in usage) for k in usage[0]}
    require(totals == record["tokens"], name)
    finished = [e for e in events if e["event"] == "item.completed"]
    launches = [e for e in finished if e.get("tool") == "spawn_agent"
                and e.get("type") == "collab_tool_call" and e.get("status") == "completed"]
    completions = [e for e in finished if e.get("type") == "sub_agent_activity"
                   and e.get("kind") == "completed"]
    require(len(launches) == record["workers_started"], name)
    require(len(completions) == record["workers_completed"], name)
    commands = [e for e in finished if e.get("type") == "command_execution"]
    require(len(commands) == record["command_count"], name)
    if name[0] in "RH":
        require(not commands, name)
    if name[0] == "H":
        history(folder, record, events)
    if name[0] == "F":
        check_page_calls(folder, commands)


def check_page_calls(folder, commands):
    log = read(folder / "changes.json")["reads.jsonl"]
    for line, event in zip(log.splitlines(), commands, strict=True):
        call = json.loads(line)
        cmd = f"/bin/zsh -lc 'node page.mjs {call['cursor']}'"
        require(event["command_hash"] == digest(cmd.encode()), folder)
        expected = 0 if call["outcome"] == "ok" else 75
        require(event["exit_code"] == expected, folder)


def history(folder, record, events):
    name = record["id"]
    threads = [e["thread"] for e in events if e["event"] == "thread.started"]
    require(len(threads) == 2 and (threads[0] == threads[1]) == record["same_thread"], name)
    handoff = (folder / "handoff.txt").read_text()
    require(len(handoff) == record["invocations"][0]["handoff_chars"], name)
    if not record["same_thread"]:
        prompt = (folder / "answer.md").read_text()
        require(prompt.endswith(handoff[:440].rstrip() + "\n"), name)


def summary(record, result):
    tokens = record["tokens"]
    return {
        "id": record["id"], "task": record["task"], "model": record["model"],
        "effort": record["effort"], "verdict": record["verdict"],
        "passed": result.get("passed", int(result["verdict"] == "pass")),
        "total": result.get("total", 1), "team_verified": result.get("team_verified"),
        "workers_started": record["workers_started"], "workers_completed": record["workers_completed"],
        "wall_s": record["wall_s"], "commands": record["command_count"],
        "cli_turns": record["cli_turns"], "input": tokens["input_tokens"],
        "cached_input": tokens["cached_input_tokens"],
        "uncached_input": tokens["input_tokens"] - tokens["cached_input_tokens"],
        "output": tokens["output_tokens"], "reasoning_output": tokens["reasoning_output_tokens"],
        "credits": record["credits"], "cost_usd": record["cost_usd"],
        "started_at": record["invocations"][0]["started_at"],
        "ended_at": record["invocations"][-1]["ended_at"],
    }


def one(entry, cli, replay):
    name = entry["id"]
    folder = ROOT / "attempts" / name
    record = read(folder / "run.json")
    require(entry.items() <= record.items(), name)
    require(record["status"] == "completed" and record["cli"] == cli, name)
    require(record["credits"] is None and record["cost_usd"] is None, name)
    path = folder / "evaluation.json"
    require(record["evaluation_sha256"] == digest(path.read_bytes()), name)
    result = read(path)
    require(record["verdict"] == result["verdict"], name)
    telemetry(folder, record)
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        inputs(record, folder, work)
        if replay:
            require(evaluate(folder, work, record) == result, name)
    return summary(record, result)


def rows_as_csv(rows):
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def usage(rows):
    doc = read(ROOT / "usage-deltas.json")
    batches = doc["batches"]
    require([b["family"] for b in batches] == list(FAMILIES), "batch order")
    previous = None
    for batch in batches:
        group = [r for r in rows if r["id"][0] == batch["family"]]
        start = datetime.fromisoformat(batch["from"])
        end = datetime.fromisoformat(batch["to"])
        require(previous is None or start == previous, "batch boundaries")
        # Account timestamps have whole-second resolution.
        require(start <= datetime.fromisoformat(group[0]["started_at"]), "batch start")
        last = datetime.fromisoformat(group[-1]["ended_at"]).replace(microsecond=0)
        require(last <= end, "batch end")
        previous = end
    require(sum(Decimal(b["credits_decrease"]) for b in batches)
            == Decimal(doc["credits_decrease"]), "credit delta")
    require(sum(b["weekly_used_pp"] for b in batches) == doc["weekly_used_pp"], "weekly usage")


def check(replay):
    plan = read(ROOT / "plan.json")
    require(digest((ROOT / "protocol.md").read_bytes()) == plan["protocol_sha256"], "protocol")
    ids = [entry["id"] for entry in plan["assignments"]]
    require(Counter(x[0] for x in ids) == FAMILIES and len(ids) == len(set(ids)), "plan")
    require(set(ids) == {d.name for d in (ROOT / "attempts").iterdir()}, "attempts")
    require((ROOT / "SHA256SUMS").read_text() == "".join(manifest()), "manifest")
    rows = [one(entry, plan["cli"], replay) for entry in plan["assignments"]]
    previous = datetime.fromisoformat(plan["registered_at"])
    for row in rows:
        end = datetime.fromisoformat(row["ended_at"])
        require(previous <= datetime.fromisoformat(row["started_at"]) < end, row["id"])
        previous = end
    usage(rows)
    require((ROOT / "results.csv").read_text() == rows_as_csv(rows), "results.csv")
    print(f"Verified {len(rows)} records and {sum(r['cli_turns'] for r in rows)} CLI turns.")
    if replay:
        print("All saved scores reproduced.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Run the macOS offline scorers.")
    check(parser.parse_args().replay)
