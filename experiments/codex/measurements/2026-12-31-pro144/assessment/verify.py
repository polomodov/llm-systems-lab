"""Verify the study, optionally executing the archived submissions on macOS."""
import argparse
import importlib.util
import json
from collections import Counter
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from schedule import assignments, groups
from recheck import validate_reviews
from study import PREVIOUS, REPAIRS, ROOT, evaluate, populate, prior, repair_score


def shared_checks():
    spec = importlib.util.spec_from_file_location("pro108", PREVIOUS / "assessment/verify.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


shared = shared_checks()
load, require, sha, csv_text = shared.load, shared.require, shared.sha, shared.csv_text
ATTEMPTS = ROOT / "attempts"
COUNTS = {"D": 24, "B": 36, "R": 36, "H": 48}
STAGES = {"D": "solve", "B": "repair", "R": "review", "H": "handoff"}
LAUNCH_COPIES = {
    f"{ROOT.name}/assessment/schedule.py": ROOT / "frozen/assessment/schedule.py.txt",
}


def manifest():
    result = []
    for file in sorted(ROOT.rglob("*")):
        name = file.relative_to(ROOT).as_posix()
        if name == "SHA256SUMS" or "__pycache__" in file.parts:
            continue
        require(not file.is_symlink(), name)
        if file.is_file():
            result.append(f"{sha(file)}  {name}\n")
    return "".join(result)


def summary(record, score):
    row = shared.summary(record, score)
    for key in ("strategy", "field", "boat"):
        row[key] = record.get(key)
    for key in ("defective", "flagged", "witness_valid", "format_valid"):
        row[key] = score.get(key)
    if record["task"] == "history":
        row.update(format="json", position="after")
    return row


def check_inline(folder, record, prompt):
    path = ROOT / "inputs" / (record["task"] + ".json")
    key = f"{record['case']:02}" if record["task"] == "reviews" else folder.name.rsplit("-", 1)[0]
    require(record["input_sha256"] == sha(path), path)
    require(prompt.endswith("\n\n" + load(path)[key].rstrip() + "\n"), folder)
    require(not record["changed"] and not (folder / "changes.json").exists(), folder)


def restore(work, folder, record, prompt):
    if record["id"][0] in "RH":
        check_inline(folder, record, prompt)
        return
    populate(work, record)
    before = {p.relative_to(work).as_posix(): sha(p) for p in work.rglob("*") if p.is_file()}
    require(before == record["inputs"], folder)
    modules = sorted(p.relative_to(work).as_posix() for p in (work / "src").glob("*.mjs"))
    if record.get("workers"):
        assignment = " | ".join(", ".join(files) for files in groups(record, modules))
        require(f"Groups: {assignment}. Wait for everyone" in prompt, folder)
    delta = folder / "changes.json"
    edits = load(delta) if delta.exists() else {}
    require(edits.keys() == record["changed"].keys() and edits.keys() <= set(modules), folder)
    for rel, contents in edits.items():
        target = work / rel
        if contents is None:
            target.unlink()
        else:
            target.write_text(contents, encoding="utf-8")
        actual = sha(target) if target.exists() else None
        require(actual != before[rel] and actual == record["changed"][rel], target)


def check_command(record, args):
    family = record["id"][0]
    name = record["id"]
    sandbox = "read-only" if family in "RH" else "workspace-write"
    require(record["permission"] == "never" and record["sandbox"] == sandbox, name)
    options = {"--model": record["model"], "--effort": record["effort"],
               "--web-search": "disabled", "-s": sandbox}
    for flag, value in options.items():
        require(args[args.index(flag) + 1] == value, name)
    required = {'forced_login_method="chatgpt"', 'approval_policy="never"',
                '--ignore-user-config', '--no-read-memories', 'project_doc_max_bytes=0'}
    if record.get("workers"):
        required.update({"--subagents", "agents.max_depth=1", f"agents.max_threads={record['workers'] + 1}"})
    else:
        required.add("--no-subagents")
    require(required.issubset(args) and ("--ephemeral" in args) == (family != "D"), name)
    require({args[i + 1] for i, arg in enumerate(args) if arg == "--disable"} ==
            {"apps", "plugins", "hooks"}, name)


def inspect(entry, cli, replay):
    folder = ATTEMPTS / entry["id"]
    r = load(folder / "run.json")
    require(r["cli"] == cli and r["status"] == "completed" and entry.items() <= r.items(), folder)
    call, = r["invocations"]
    check_command(r, call["command"])
    require(call["stage"] == STAGES[folder.name[0]], folder)
    prompt = folder / (call["stage"] + ".md")
    require(sha(prompt) == call["prompt_sha256"], prompt)
    require(0 < r["wall_s"] == call["elapsed_s"] and call["exit_code"] == 0, folder)
    require(len(call["usage"]) == r["cli_turns"] > 0, folder)
    totals = {key: sum(t[key] for t in call["usage"]) for key in call["usage"][0]}
    require(totals == r["tokens"] and all(r[k] is None for k in r["metrics_unavailable"]), folder)
    thread = shared.activity(folder, r, call)
    path = folder / "evaluation.json"
    score = load(path)
    require(sha(path) == r["evaluation_sha256"] and r["verdict"] == score["verdict"], path)
    with TemporaryDirectory() as location:
        work = Path(location).resolve()
        restore(work, folder, r, prompt.read_text(encoding="utf-8"))
        if replay:
            require(evaluate(folder, work, r) == score, folder)
    return summary(r, score), thread


def check_freeze(batch, runs):
    family = batch["family"]
    frozen = load(ROOT / f"freeze-{family}.json")
    for key in ("plan.json", "protocol.md", "assessment/schedule.py", "assessment/study.py"):
        require(f"{ROOT.name}/{key}" in frozen["sha256"], family)
    for rel, digest in frozen["sha256"].items():
        file = LAUNCH_COPIES.get(rel, ROOT.parent / rel).resolve()
        require(file.is_relative_to(ROOT) or file.is_relative_to(PREVIOUS), file)
        require(sha(file) == digest, file)
    start = datetime.fromisoformat(runs[0]["started_at"])
    finish = datetime.fromisoformat(runs[-1]["ended_at"]).replace(microsecond=0)
    require(datetime.fromisoformat(frozen["recorded_at"]) <= start, family)
    require(datetime.fromisoformat(batch["from"]) <= start and
            finish <= datetime.fromisoformat(batch["to"]), family)


def check_batches(rows):
    doc = load(ROOT / "usage-deltas.json")
    spans = doc["batches"]
    require([item["family"] for item in spans] == list(COUNTS), "usage intervals")
    require(all(a["to"] == b["from"] for a, b in zip(spans, spans[1:])), "boundaries")
    for field in ("weekly_used_pp", "credits_decrease"):
        require(Decimal(doc[field]) == sum(Decimal(item[field]) for item in spans), field)
    for item in spans:
        check_freeze(item, [r for r in rows if r["id"][0] == item["family"]])


def check_baselines():
    for task, expected in (("stream", (8, 43)), ("dispatch", (9, 40))):
        with TemporaryDirectory() as location:
            work = Path(location).resolve()
            populate(work, {"task": task, "size": 8})
            pre = prior.check_code(task, work)
            require((pre["passed"], pre["total"]) == expected, task)
    for task in REPAIRS:
        with TemporaryDirectory() as location:
            work = Path(location).resolve()
            populate(work, {"task": task})
            pre = repair_score(task, work)
            require(set(pre["failed"]) == set(pre["bug_cases"]), task)
            require(pre["fixed"] == 0 and not pre["regressions"], task)


def verify(replay):
    from names import prompts

    require((ROOT / "SHA256SUMS").read_text(encoding="utf-8") == manifest(), "manifest")
    plan = load(ROOT / "plan.json")
    require(plan["protocol_sha256"] == sha(ROOT / "protocol.md"), "protocol")
    require(plan["assignments"] == list(assignments()), "conditions and order")
    ids = {entry["id"] for entry in plan["assignments"]}
    require(Counter(n[0] for n in ids) == COUNTS and len(plan["assignments"]) == 144, "matrix")
    require({p.name for p in ATTEMPTS.iterdir()} == ids, "submission IDs")
    require(prompts() == load(ROOT / "inputs/history.json"), "handoff variants")
    if replay:
        check_baselines()
        validate_reviews()
    last = datetime.fromisoformat(plan["registered_at"])
    threads = set()
    rows = []
    for item in plan["assignments"]:
        row, thread = inspect(item, plan["cli"], replay)
        start = datetime.fromisoformat(row["started_at"])
        end = datetime.fromisoformat(row["ended_at"])
        require(thread not in threads and last <= start < end, item["id"])
        threads.add(thread)
        rows.append(row)
        last = end
    check_batches(rows)
    require((ROOT / "results.csv").read_text(encoding="utf-8") == csv_text(rows), "summary rows")
    print(f"Verified {len(threads)} lead threads, {len(rows)} assignments and four usage intervals.")
    if replay:
        print("Reproduced all scores and checked 10 starting workspaces and 12 review patches.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Rescore locally on macOS.")
    verify(parser.parse_args().replay)
