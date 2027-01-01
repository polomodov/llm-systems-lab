"""Validate the 72-run archive, with optional offline rescoring."""
import argparse
import importlib.util
from datetime import datetime
from decimal import Decimal

from design import ROOT, SOURCE, WIDTH, assignments, evaluate, material, reverse_files


def load_previous():
    spec = importlib.util.spec_from_file_location("pro144", SOURCE / "assessment/verify.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


base = load_previous()
load, sha, require = base.load, base.sha, base.require
ATTEMPTS = ROOT / "attempts"
PLAN = ROOT / "plan.json"
LAUNCH_COPIES = {
    f"{ROOT.name}/assessment/design.py": ROOT / "frozen/assessment/design.py.txt",
}
PREFIX = ("Use only this prompt, no files, tools, external resources or delegation. "
          "Return a single JSON value without markdown. Use English.\n\n")


def manifest():
    entries = []
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if "__pycache__" in rel.parts or rel.as_posix() == "SHA256SUMS":
            continue
        require(not path.is_symlink(), rel)
        if path.is_file():
            entries.append(f"{sha(path)}  {rel.as_posix()}\n")
    return "".join(entries)


def summary(record, score):
    row = base.summary(record, score)
    row["order"] = record.get("order")
    return row


def check_request(folder, record, call):
    base.check_command(record, call["command"])
    stage = base.STAGES[folder.name[0]]
    path = folder / f"{stage}.md"
    require(call["stage"] == stage and sha(path) == call["prompt_sha256"], path)
    expected = PREFIX + material(record).rstrip() + "\n"
    require(path.read_text(encoding="utf-8") == expected, path)
    if stage == "handoff":
        reference = record["id"].rsplit("-", 1)[0] + "-1"
        original = SOURCE / "attempts" / reference / "handoff.md"
        require(sha(path) == sha(original), path)
    elif record["order"] == "reversed":
        original = material({**record, "order": "original"})
        require(reverse_files(material(record)) == original, path)
    input_file = SOURCE / "inputs" / (record["task"] + ".json")
    require(record["input_sha256"] == sha(input_file), folder)
    require(not record["changed"] and not (folder / "changes.json").exists(), folder)
    require(call["elapsed_s"] == record["wall_s"] > 0 and call["exit_code"] == 0, folder)
    usage = call["usage"]
    require(len(usage) == record["cli_turns"] > 0, folder)
    require(all(record[key] is None for key in record["metrics_unavailable"]), folder)
    require({k: sum(t[k] for t in usage) for k in usage[0]} == record["tokens"], folder)


def inspect(entry, cli, replay):
    folder = ATTEMPTS / entry["id"]
    record = load(folder / "run.json")
    require(record["status"] == "completed" and record["cli"] == cli, folder)
    require(entry.items() <= record.items(), folder)
    call, = record["invocations"]
    check_request(folder, record, call)
    thread = base.shared.activity(folder, record, call)
    path = folder / "evaluation.json"
    score = load(path)
    require(record["evaluation_sha256"] == sha(path) and score["verdict"] == record["verdict"], path)
    if replay:
        require(evaluate(folder, None, record) == score, path)
    return summary(record, score), thread


def check_family(span, rows, previous):
    family = span["family"]
    snapshot = load(ROOT / f"freeze-{family}.json")
    sources = snapshot["sha256"]
    for key in (PLAN.name, "protocol.md", "assessment/design.py"):
        require(f"{ROOT.name}/{key}" in sources, key)
    for name, digest in sources.items():
        path = LAUNCH_COPIES.get(name, ROOT.parent / name).resolve()
        require(path.is_relative_to(ROOT.parent) and sha(path) == digest, path)
    boundary = datetime.fromisoformat(span["from"])
    frozen = datetime.fromisoformat(snapshot["recorded_at"])
    width = WIDTH[family]
    for start in range(0, len(rows), width):
        wave = rows[start:start + width]
        starts = [datetime.fromisoformat(r["started_at"]) for r in wave]
        ends = [datetime.fromisoformat(r["ended_at"]) for r in wave]
        require(min(starts) >= max(previous, boundary, frozen), wave[0]["id"])
        require(all(a < b for a, b in zip(starts, ends, strict=True)), family)
        previous = max(ends)
    require(previous.replace(microsecond=0) <= datetime.fromisoformat(span["to"]), family)
    return previous


def check_batches(rows):
    usage = load(ROOT / "usage-deltas.json")
    first, second = usage["batches"]
    require((first["family"], second["family"]) == ("H", "R"), "family order")
    require(first["to"] == second["from"], "sampling boundary")
    for key in ("credits_decrease", "weekly_used_pp"):
        require(Decimal(first[key]) + Decimal(second[key]) == Decimal(usage[key]), key)
    registered = datetime.fromisoformat(load(PLAN)["registered_at"])
    end = check_family(first, rows[:48], registered)
    check_family(second, rows[48:], end)


def verify(replay):
    require(manifest() == (ROOT / "SHA256SUMS").read_text(encoding="utf-8"), "manifest")
    plan = load(PLAN)
    require(plan["protocol_sha256"] == sha(ROOT / "protocol.md"), "protocol")
    entries = plan["assignments"]
    require(entries == list(assignments()) and len(entries) == 72, "registered plan")
    names = {e["id"] for e in entries}
    require(len(names) == 72 and names == {p.name for p in ATTEMPTS.iterdir()}, "attempts")
    evidence = [inspect(e, plan["cli"], replay) for e in entries]
    rows = [row for row, _ in evidence]
    require(len({thread for _, thread in evidence}) == 72, "unique sessions")
    check_batches(rows)
    require(base.csv_text(rows) == (ROOT / "results.csv").read_text(encoding="utf-8"), "results")
    print("Verified 72 distinct leads, all prompts, worker and token counts, waves and usage deltas.")
    if replay:
        print("All 72 evaluations reproduced.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true", help="Rescore the saved inline answers.")
    verify(parser.parse_args().replay)
