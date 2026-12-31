"""Validate the 108 saved assignments and replay their scores without a Codex login."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import datetime
from decimal import Decimal
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from fixtures import MIGRATIONS, REPAIRS, ROOT, populate
from grade import check_code, evaluate

COUNTS = {"D": 36, "B": 24, "H": 48}
STAGES = {"D": "solve", "B": "repair", "H": "handoff"}
LEAD = "gpt-6.2-sol"
MODELS = {"astra": "gpt-6.3-astra", "sol": LEAD, "terra": "gpt-6.1-terra"}
ATTEMPTS = ROOT / "attempts"
# Files refactored after collection. Preserve the launch digest of every original.
FROZEN = {
    "D": {"assessment/dispatch.mjs", "assessment/stream.mjs"},
    "B": {
        "inputs/bug2/src/apply.mjs", "inputs/bug2/src/compact.mjs",
        "inputs/bug4/src/combine.mjs", "inputs/bug4/src/inspect.mjs",
    },
    "H": {"assessment/handoffs.py"},
}


def require(ok, label):
    if not ok:
        raise ValueError(f"Evidence mismatch for {label}")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def manifest():
    lines = []
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if "__pycache__" in rel.parts or rel.as_posix() == "SHA256SUMS":
            continue
        require(not path.is_symlink(), rel)
        if path.is_file():
            lines.append(f"{sha(path)}  {rel.as_posix()}\n")
    return "".join(lines)


def matrix():
    for task, n, w, rep in product(MIGRATIONS, [4, 6, 8], [0, 4], [1, 2, 3]):
        yield {
            "id": f"D-{w}-{task}-{n}-{rep}", "task": task, "model": LEAD,
            "size": n, "workers": w, "repeat": rep, "effort": "medium",
        }
    for task, model, rep in product(REPAIRS, MODELS, [1, 2]):
        yield {
            "id": f"B-{model}-{task[-1]}-{rep}", "task": task, "model": MODELS[model],
            "repeat": rep, "effort": "medium",
        }
    for case, fmt, pos, rep in product(range(1, 7), ["prose", "json"], ["before", "after"], [1, 2]):
        yield {
            "id": f"H-{fmt}-{pos}-{case}-{rep}", "task": "history", "model": LEAD,
            "repeat": rep, "format": fmt, "position": pos, "case": case, "effort": "medium",
        }


def launch_file(family, rel):
    if rel in FROZEN[family]:
        return ROOT / "frozen" / f"{rel}.txt"
    return ROOT / rel


def restore_seed(work, task):
    prefix = f"inputs/{task}/"
    originals = [rel for rel in FROZEN["B"] if rel.startswith(prefix)]
    for rel in originals:
        (work / rel.removeprefix(prefix)).write_bytes(launch_file("B", rel).read_bytes())
    return bool(originals)


def reconstruct(work, folder, record):
    delta = folder / "changes.json"
    changes = load(delta) if delta.exists() else {}
    require(changes.keys() == record["changed"].keys(), delta)
    if record["task"] == "history":
        source = ROOT / "inputs/history.json"
        require(not changes and sha(source) == record["input_sha256"], source)
        prompt = (folder / "handoff.md").read_text(encoding="utf-8")
        require(prompt.endswith("\n\n" + load(source)[folder.name.rsplit("-", 1)[0]] + "\n"), folder)
        return
    populate(work, record)
    restore_seed(work, record["task"])
    originals = {p.relative_to(work).as_posix(): sha(p) for p in work.rglob("*") if p.is_file()}
    require(originals == record["inputs"], folder)
    allowed = {f"src/{p.name}" for p in (work / "src").glob("*.mjs")}
    require(changes.keys() <= allowed, delta)
    for rel, body in changes.items():
        path = work / rel
        if body is None:
            path.unlink()
        else:
            path.write_text(body, encoding="utf-8")
        digest = sha(path) if path.exists() else None
        require(digest == record["changed"][rel] and digest != originals[rel], path)


def activity(folder, record, call):
    log = folder / "events.jsonl"
    events = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    require(len(events) == call["events"] and {e["stage"] for e in events} == {call["stage"]}, log)
    thread, = [e["thread"] for e in events if e["event"] == "thread.started"]
    require(sum(e["event"] == "turn.completed" for e in events) == record["cli_turns"], log)
    counts = Counter()
    children = set()
    for e in events:
        if e["event"] != "item.completed":
            continue
        if e.get("type") == "command_execution":
            counts["command_count"] += 1
        if e.get("type") == "sub_agent_activity" and e.get("kind") == "completed":
            counts["workers_completed"] += 1
        if e.get("tool") == "spawn_agent" and e.get("status") == "completed":
            counts["workers_started"] += 1
            children.update(e.get("children", []))
    require(len(children) == counts["workers_started"], log)
    for metric in ("command_count", "workers_started", "workers_completed"):
        require(counts[metric] == record[metric], log)
    return thread


def validate_call(folder, record):
    call, = record["invocations"]
    family = folder.name[0]
    stage = STAGES[family]
    require(call["stage"] == stage and sha(folder / f"{stage}.md") == call["prompt_sha256"], folder)
    require(call["exit_code"] == 0 and call["elapsed_s"] == record["wall_s"] > 0, folder)
    args = call["command"]
    sandbox = "read-only" if family == "H" else "workspace-write"
    require(record["sandbox"] == sandbox and record["permission"] == "never", folder)
    flags = {"--model": record["model"], "--effort": "medium", "-s": sandbox, "--web-search": "disabled"}
    require(all(args[args.index(flag) + 1] == value for flag, value in flags.items()), folder)
    required = {'forced_login_method="chatgpt"', 'approval_policy="never"', '--ignore-user-config'}
    required.add("--subagents" if record.get("workers") else "--no-subagents")
    require(required.issubset(args) and ("--ephemeral" in args) == (family != "D"), folder)
    require(all(record[k] is None for k in record["metrics_unavailable"]), folder)
    require(len(call["usage"]) == record["cli_turns"] > 0, folder)
    totals = {k: sum(turn[k] for turn in call["usage"]) for k in call["usage"][0]}
    require(totals == record["tokens"], folder)
    return activity(folder, record, call)


def summary(record, score):
    call, = record["invocations"]
    tokens = record["tokens"]
    result = {k: record.get(k) for k in (
        "id", "task", "model", "effort", "repeat", "size", "workers", "workers_started",
        "workers_completed", "case", "format", "position", "command_count", "wall_s", "verdict",
    )}
    result.update({k: score.get(k) for k in (
        "passed", "total", "team_verified", "fixed", "target_correct", "target_abstention",
        "correct_known", "correct_unknown", "other_abstentions", "wrong_facts", "unsupported_guesses",
    )})
    edits = score.get("reported_lead_edits")
    result.update(
        lead_rework_files=len(set(edits)) if edits is not None else None,
        changed_files=len(record["changed"]),
        defect_cases=len(score["bug_cases"]) if "bug_cases" in score else None,
        controls=len(score["regression_cases"]) if "regression_cases" in score else None,
        regressions=len(score["regressions"]) if "regressions" in score else None,
        input=tokens["input_tokens"], cached_input=tokens["cached_input_tokens"],
        uncached_input=tokens["input_tokens"] - tokens["cached_input_tokens"],
        output=tokens["output_tokens"], reasoning_output=tokens["reasoning_output_tokens"],
        credits=record["credits"], cost_usd=record["cost_usd"],
        started_at=call["started_at"], ended_at=call["ended_at"],
    )
    return result


def inspect(entry, cli, replay):
    folder = ATTEMPTS / entry["id"]
    record = load(folder / "run.json")
    require(entry.items() <= record.items() and record["cli"] == cli, folder)
    require(record["status"] == "completed", folder)
    thread = validate_call(folder, record)
    evaluation = folder / "evaluation.json"
    score = load(evaluation)
    require(sha(evaluation) == record["evaluation_sha256"], evaluation)
    require(score["verdict"] == record["verdict"], evaluation)
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        reconstruct(work, folder, record)
        if replay:
            require(evaluate(folder, work, record) == score, evaluation)
    return summary(record, score), thread


def csv_text(rows):
    out = io.StringIO()
    table = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    table.writeheader()
    table.writerows(rows)
    return out.getvalue()


def check_batch(batch, subset):
    family = batch["family"]
    freeze = load(ROOT / f"freeze-{family}.json")
    required = {"protocol.md", "plan.json", "assessment/fixtures.py", "assessment/grade.py"}
    require(required | FROZEN[family] <= freeze["sha256"].keys(), family)
    for rel, expected in freeze["sha256"].items():
        path = launch_file(family, rel).resolve()
        require(path.is_relative_to(ROOT) and sha(path) == expected, path)
    first = datetime.fromisoformat(subset[0]["started_at"])
    last = datetime.fromisoformat(subset[-1]["ended_at"]).replace(microsecond=0)
    require(datetime.fromisoformat(freeze["recorded_at"]) <= first, family)
    require(datetime.fromisoformat(batch["from"]) <= first, family)
    require(last <= datetime.fromisoformat(batch["to"]), family)


def check_batches(rows):
    usage = load(ROOT / "usage-deltas.json")
    batches = usage["batches"]
    require(list(COUNTS) == [batch["family"] for batch in batches], "batch sequence")
    for prev, nxt in zip(batches, batches[1:]):
        require(prev["to"] == nxt["from"], "account sample boundary")
    for batch in batches:
        check_batch(batch, [r for r in rows if r["id"][0] == batch["family"]])
    for key in ("weekly_used_pp", "credits_decrease"):
        require(sum(Decimal(b[key]) for b in batches) == Decimal(usage[key]), key)


def check_seeds():
    sizes = [4, 6, 8]
    for task, baseline in (("dispatch", [(4, 20), (8, 30), (9, 40)]),
                           ("stream", [(3, 23), (7, 33), (8, 43)])):
        for size, expected in zip(sizes, baseline, strict=True):
            with TemporaryDirectory() as tmp:
                work = Path(tmp).resolve()
                populate(work, {"task": task, "size": size})
                score = check_code(task, work)
                require((score["passed"], score["total"]) == expected, f"{task} {size} seed")
    for task, expected in zip(REPAIRS, [(9, 18), (9, 18), (9, 19), (10, 21)], strict=True):
        with TemporaryDirectory() as tmp:
            work = Path(tmp).resolve()
            populate(work, {"task": task})
            score = check_code(task, work)
            if restore_seed(work, task):
                require(check_code(task, work) == score, f"{task} launch and current seeds")
            require((score["passed"], score["total"]) == expected, task)
            require(set(score["failed"]) == set(score["bug_cases"]), f"{task} seed")


def verify(replay):
    require(manifest() == (ROOT / "SHA256SUMS").read_text(encoding="utf-8"), "file hashes")
    plan = load(ROOT / "plan.json")
    require(sha(ROOT / "protocol.md") == plan["protocol_sha256"], "protocol")
    expected = {item["id"]: item for item in matrix()}
    entries = plan["assignments"]
    require(expected == {e["id"]: e for e in entries}, "matrix")
    require(len(entries) == len(expected) == 108, "assignment count")
    require(expected.keys() == {p.name for p in ATTEMPTS.iterdir()}, "assignment folders")
    if replay:
        check_seeds()
    previous = datetime.fromisoformat(plan["registered_at"])
    rows, threads = [], set()
    for entry in entries:
        row, thread = inspect(entry, plan["cli"], replay)
        start, end = (datetime.fromisoformat(row[key]) for key in ("started_at", "ended_at"))
        require(previous <= start < end and thread not in threads, row["id"])
        previous = end
        threads.add(thread)
        rows.append(row)
    require(Counter(row["id"][0] for row in rows) == COUNTS, "family totals")
    check_batches(rows)
    require(csv_text(rows) == (ROOT / "results.csv").read_text(encoding="utf-8"), "CSV")
    print(f"Validated {len(rows)} runs, {len(threads)} lead threads and {len(COUNTS)} usage intervals.")
    if replay:
        print("All independent scores reproduced.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Run independent checks again on macOS.")
    verify(parser.parse_args().replay)
