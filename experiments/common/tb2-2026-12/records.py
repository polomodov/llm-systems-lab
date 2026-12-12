"""Turn finished Terminal-Bench 2.0 trials into lab run records. No network access.

    python records.py convert --tranche W1 --machine ryzen --authorization W1.json --costs costs-W1.json
    python records.py convert ... --dry-run

Reads the launcher ledger and Harbor's trial directories under .cache/tb2-2026-12/<tranche>/<machine>/
and writes one results/runs/<date>-tb2-<trial>/ per finished trial:

    run.json                  validated by scripts/lib/records.mjs (task tb2-<name>, agent tb2-terminal-agent)
    inputs/manifest.json      trial, plan hash, tranche/subset/snapshot hashes, task pin, Harbor job config,
                              lab commit, authorization reference (project and key IDs, never a key)
    evaluation/result.json    Harbor's trial result.json, the verdict's evidence
    trace/trajectory.json     the ATIF trajectory, with --copy-trajectory
    trace/pointer.json        otherwise: where the trajectory is, its size and SHA-256

Records are written only for a tranche that accounting.py reconciles against the OpenAI bill, so
every record is backed by billed spend. W0 never becomes run records: it qualifies, it does not count.
A record is never overwritten: an existing directory with different content stops the conversion.
"""

import argparse
import datetime as dt
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import accounting
from launcher import AGENT_ENDED_EXCEPTIONS, AUTHORIZATIONS, BILLING, HERE, METADATA, OUT_ROOT, ROOT, TRANCHES, Trial, input_hashes, job_config, load, pick, plan

RUNS = ROOT / "results" / "runs"
CATALOG = load(HERE / "catalog" / "registration.json")
RUNNER_VERSION = "tb2-2026-12-records-v1"
RUN_JSON = "run.json"
MANIFEST = "inputs/manifest.json"
SECRET = re.compile(r"sk-[A-Za-z0-9_-]{16,}")
SAFE_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
METRICS = ("permissions.asked", "loop.turns", "loop.budget_usd", "loop.cost_usd", "loop.tokens_in", "loop.tokens_out", "loop.wall_clock_s", "loop.compactions", "loop.subagents")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def dump(data: dict) -> bytes:
    return (json.dumps(data, indent=2, sort_keys=False) + "\n").encode()


def parse(value: str) -> dt.datetime:
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"timestamp without zone: {value}")
    return parsed


def iso(value: str | None) -> str | None:
    """Harbor writes datetimes with offsets; records use UTC with a Z."""
    return parse(value).astimezone(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ") if value else None


def reward_of(result: dict) -> float | None:
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    value = rewards.get("reward")
    return float(value) if isinstance(value, (int, float)) else None


def verdict_of(result: dict) -> tuple[str, str, str]:
    """(status, verdict, stop_reason) under Harbor 0.25.0's error policy."""
    exception = (result.get("exception_info") or {}).get("exception_type")
    reward = reward_of(result)
    valid = exception is None or exception in AGENT_ENDED_EXCEPTIONS
    stop = "completed" if exception is None else exception
    if valid and reward is not None:
        return "completed", "pass" if reward >= 1 else "fail", stop
    return "aborted", "aborted", stop if exception else "no_reward"


def trial_dir(event: dict, out: Path) -> Path | None:
    """Harbor's trial directory, or None when Harbor wrote no result (the launcher records that as no_result)."""
    found = sorted((out / "jobs" / event["trial"]).glob("*/result.json"))
    if len(found) > 1:
        raise SystemExit(f"{event['trial']}: expected one trial result.json, found {len(found)}")
    return found[0].parent if found else None


def ledger_result(event: dict, context: dict) -> tuple[dict, bytes]:
    """A result-shaped view of a trial Harbor never finished, from the ledger alone; the event is the evidence."""
    admitted = context["admitted"].get(event["trial"]) or event["at"]
    view = {"started_at": admitted, "finished_at": event["at"], "agent_info": {}, "agent_result": None,
            "exception_info": {"exception_type": event.get("exception") or "NoResult"}}
    return view, dump(event)


def check_job_config(event: dict, context: dict) -> dict | None:
    """The saved Harbor job config, verified against what the current inputs would generate for this trial."""
    path = context["out"] / "trials" / event["trial"] / "config.json"
    if not path.is_file():
        return None
    saved = json.loads(path.read_text())
    trial = Trial(**{k: event[k] for k in ("id", "tranche", "harness", "model", "task", "repeat", "machine")})
    expected = job_config(trial, context["tranches"], context["meta"], context["dataset"], Path(saved.get("jobs_dir", "")))
    if saved != expected:
        raise SystemExit(f"{event['trial']}: the executed job config differs from what the current inputs generate; convert from the lab commit that ran it")
    return saved


def turns_from(trajectory: Path) -> int | None:
    try:
        steps = json.loads(trajectory.read_text()).get("steps")
    except (OSError, ValueError, AttributeError):
        return None
    if not isinstance(steps, list):
        return None
    return sum(1 for step in steps if isinstance(step, dict) and step.get("source") == "agent")


def slug(name: str) -> str:
    """Lab IDs allow [a-z0-9-]; one TB2 task name has a dot (install-windows-3.11)."""
    return name.lower().replace(".", "-")


def run_id(event: dict, started_at: str) -> str:
    rid = f"{started_at[:10]}-tb2-{slug(event['trial'])}"
    if not SAFE_ID.match(rid[11:]):
        raise SystemExit(f"{event['trial']}: cannot form a run ID")
    return rid


def identity(result: dict, model_id: str, usage_note: str | None) -> tuple[str | None, str]:
    usage = (result.get("agent_result") or {}).get("model_usage") or {}
    names = sorted(usage)
    observed = names[0] if len(names) == 1 else None
    harness = f"harness-reported model_usage keys {names}" if names else "harness reported no model_usage"
    evidence = f"Requested {model_id} on the tranche's dedicated OpenAI project; {harness}"
    return observed, f"{evidence}; {usage_note}" if usage_note else evidence


def trace_files(trajectory: Path, event: dict, context: dict, copy_trajectory: bool) -> dict[str, bytes]:
    if not trajectory.is_file():
        return {"trace/.gitkeep": b""}
    data = trajectory.read_bytes()
    if copy_trajectory:
        return {"trace/trajectory.json": data}
    where = f".cache/tb2-2026-12/{event['tranche']}/{event['machine']}/{trajectory.relative_to(context['out'])}"
    return {"trace/pointer.json": dump({"machine": context["machine"], "path": where, "bytes": len(data), "sha256": sha256_bytes(data)})}


def loop_of(result: dict, turns: int | None, stop: str) -> tuple[dict, dict]:
    """The record's loop block and the reasons for every metric it leaves null."""
    agent = result.get("agent_result") or {}
    unavailable = {
        "permissions.asked": "Harbor adapters run without approval prompts; prompts are not counted.",
        "loop.budget_usd": "No per-trial budget; spend is capped per tranche and machine by launcher.py.",
        "loop.compactions": "Not reported by Harbor 0.25.0 result.json.",
        "loop.subagents": "Not reported by Harbor 0.25.0 result.json.",
    }
    loop = {
        "turns": turns,
        "stop_reason": stop,
        "budget_usd": None,
        "cost_usd": agent.get("cost_usd"),
        "tokens_in": agent.get("n_input_tokens"),
        "tokens_out": agent.get("n_output_tokens"),
        "wall_clock_s": round((parse(result["finished_at"]) - parse(result["started_at"])).total_seconds(), 3),
        "compactions": None,
        "subagents": None,
    }
    reasons = {
        "turns": "No readable ATIF trajectory with steps.",
        "cost_usd": "The harness did not report cost; billed spend is per tranche in the manifest's reconciliation.",
        "tokens_in": "The harness did not report input tokens.",
        "tokens_out": "The harness did not report output tokens.",
    }
    unavailable.update({f"loop.{key}": reason for key, reason in reasons.items() if loop[key] is None})
    return loop, {k: unavailable[k] for k in METRICS if k in unavailable}


def notes_for(event: dict, version: str | None, pinned: str | None, exception: str | None) -> str:
    notes = [f"Terminal-Bench 2.0 trial {event['trial']} on machine {event['machine']}, tranche {event['tranche']}."]
    if version != pinned:
        notes.append(f"Reported harness version {version!r} differs from the pin {pinned!r}.")
    if exception:
        notes.append(f"Harbor exception: {exception}.")
    return " ".join(notes)


def build(event: dict, context: dict, directory: Path | None, copy_trajectory: bool) -> tuple[str, dict[str, bytes]]:
    """Return the run ID and the files of its record, relative to the run directory."""
    if directory is None:
        result, result_bytes = ledger_result(event, context)
        evidence_name = "evaluation/ledger-event.json"
    else:
        result_bytes = (directory / "result.json").read_bytes()
        result = json.loads(result_bytes)
        evidence_name = "evaluation/result.json"
    if SECRET.search(result_bytes.decode(errors="replace")):
        raise SystemExit(f"{event['trial']}: {evidence_name} contains something shaped like an API key; not converting")
    started, finished = iso(result.get("started_at")), iso(result.get("finished_at"))
    if not started or not finished:
        raise SystemExit(f"{event['trial']}: result.json has no start or finish time")
    rid = run_id(event, started)
    tranches, meta = context["tranches"], context["meta"][event["task"]]
    harness, model = tranches["harnesses"][event["harness"]], tranches["models"][event["model"]]
    pin = load(ROOT / harness["pin"])
    agent_info = result.get("agent_info") or {}
    status, verdict, stop = verdict_of(result)
    reward = reward_of(result)
    exception = (result.get("exception_info") or {}).get("exception_type")
    trajectory = (directory or context["out"] / "missing") / "agent" / "trajectory.json"
    turns = turns_from(trajectory) if trajectory.is_file() else None
    files: dict[str, bytes] = {evidence_name: result_bytes, **trace_files(trajectory, event, context, copy_trajectory)}
    manifest = {
        "schema_version": 1,
        "study": tranches["study"],
        "trial": {k: event[k] for k in ("trial", "tranche", "harness", "model", "task", "repeat", "machine")},
        "plan_sha256": context["start"].get("plan_sha256"),
        "tranches_sha256": context["hashes"]["tranches"],
        "subset_sha256": context["hashes"]["subset"],
        "metadata_sha256": context["hashes"]["metadata"],
        "harbor_lock_sha256": context["hashes"]["harbor_lock"],
        "variant": context["tranches"]["tranches"][event["tranche"]].get("variant", "baseline"),
        "dataset": context["dataset"],
        "task": meta,
        "harbor_job_config": check_job_config(event, context),
        "harbor_task_checksum": result.get("task_checksum"),
        "lab_git_commit": context["start"].get("git_commit"),
        "authorization": {k: context["auth"].get(k) for k in ("tranche", "openai_project_id", "api_key_id", "approved_by", "approval_reference", "cap_usd")},
        "reconciliation": context["reconciliation"],
    }
    files[MANIFEST] = dump(manifest)
    loop, unavailable = loop_of(result, turns, stop)
    observed, evidence = identity(result, model["id"], context["usage_note"])
    version = agent_info.get("version")
    if directory is None:
        version, unobserved = pin.get("version"), " Harbor wrote no result; the harness version is the pin, not an observed value."
    else:
        unobserved = ""
    record = {
        "schema_version": 1,
        "run_id": rid,
        "date": rid[:10],
        "status": status,
        "harness": {"name": event["harness"], "version": version or None, "mode": "cli"},
        "agent": CATALOG["agent_id"],
        "task": f"{CATALOG['task_prefix']}{slug(event['task'])}",
        "model": {"id": model["id"], "lock": True, "reasoning": harness["kwargs"].get("reasoning_effort"), "observed_id": observed, "identity_evidence": evidence, "provider": "openai", "selection": "explicit"},
        "permissions": {"mode": f"harbor-0.25.0 {harness['harbor_agent']} adapter defaults", "blocked": [], "asked": None},
        "sandbox": {"kind": "container", "network": "full"},
        "loop": loop,
        "metrics_unavailable": unavailable,
        "inputs": {"manifest_path": MANIFEST, "manifest_sha256": sha256_bytes(files[MANIFEST]), "prepared_at": iso(context["admitted"].get(event["trial"])) or started},
        "provenance": {
            "git_commit": context["start"].get("git_commit"),
            "git_dirty": context["start"].get("git_dirty"),
            "recorded_at": context["now"],
            "runner_version": RUNNER_VERSION,
            "source_revision_reason": None if context["start"].get("git_commit") else "The launcher ledger has no lab commit; the manifest pins tranche, subset, snapshot and Harbor lock by hash.",
        },
        "execution": {
            "command": ["harbor", "run", "-c", f"trials/{event['trial']}/config.json", "--yes"],
            "cwd": f".cache/tb2-2026-12/{event['tranche']}/{event['machine']}",
            "started_at": started,
            "finished_at": finished,
            "exit_code": event.get("harbor_exit"),
            "signal": None,
            "timed_out": exception == "AgentTimeoutError",
            "image_id": meta.get("image_digest") or meta.get("docker_image"),
            "timeout_s": meta.get("agent_timeout_sec"),
            "network_policy": "Task container network as the benchmark defines it; the agent reaches the OpenAI API; harness installed at setup.",
            "budget_policy": "observed",
            "proxy_image_id": None,
        },
        "evaluation": {
            "method": "Terminal-Bench 2.0 task tests run by the Harbor 0.25.0 verifier" if directory else "No Harbor result; the launcher ledger's finished event is the only evidence",
            "evaluator": "harbor-verifier" if directory else "tb2-launcher-ledger",
            "evidence_path": evidence_name,
            "evidence_sha256": sha256_bytes(result_bytes),
            "evaluated_at": iso((result.get("verifier") or {}).get("finished_at")) or finished,
        },
        "verdict": {"result": verdict, "check_output": f"reward={reward}; exception={exception}", "human_notes": ""},
        "harness_changes": [],
        "trace_path": "trace/",
        "notes": notes_for(event, version, pin.get("version"), exception) + unobserved,
    }
    files[RUN_JSON] = dump(record)
    return rid, files


def write(rid: str, files: dict[str, bytes], runs: Path) -> str:
    target = runs / rid
    if target.exists():
        same = all((target / name).is_file() and (target / name).read_bytes() == data for name, data in files.items() if name != RUN_JSON)
        old = json.loads((target / RUN_JSON).read_text()) if (target / RUN_JSON).is_file() else None
        new = json.loads(files[RUN_JSON])
        if old is not None:
            old["provenance"]["recorded_at"] = new["provenance"]["recorded_at"]
        if same and old == new:
            return "unchanged"
        raise SystemExit(f"{rid}: a different record already exists; records are never overwritten")
    staging = runs / f".{rid}.tmp"
    shutil.rmtree(staging, ignore_errors=True)
    for name, data in files.items():
        path = staging / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    staging.rename(target)
    return "written"


def context_for(tranche: str, machine: str, auth: dict, reconciliation: dict, usage_note: str | None, out_root: Path = OUT_ROOT) -> tuple[dict, list[dict]]:
    out = out_root / tranche / machine
    ledger = out / "ledger.jsonl"
    if not ledger.is_file():
        raise SystemExit(f"No ledger at {ledger}")
    events = [json.loads(line) for line in ledger.read_text().splitlines() if line.strip()]
    starts = [e for e in events if e.get("event") == "start"]
    plans = {e.get("plan_sha256") for e in starts}
    if len(plans) != 1:
        raise SystemExit(f"{ledger}: expected one plan hash across launches, found {sorted(map(str, plans))}")
    commits = {e.get("git_commit") for e in starts}
    start = dict(starts[-1])
    if len(commits) != 1:
        start["git_commit"], start["git_dirty"] = None, None
    finished: dict[str, dict] = {}
    admitted: dict[str, str] = {}
    for event in events:
        if event.get("event") == "finished":
            finished[event["trial"]] = event
        elif event.get("event") == "admitted":
            admitted[event["trial"]] = event["at"]
    hashes = input_hashes()
    executed = [e.get("inputs_sha256") for e in starts]
    if any(h != hashes for h in executed):
        raise SystemExit(f"{ledger}: tranches, subset, snapshot or Harbor lock changed since execution (or the ledger predates input hashes); convert from the lab commit that ran it")
    metadata = load(METADATA)
    context = {
        "tranche": tranche, "machine": machine, "out": out, "start": start, "admitted": admitted,
        "tranches": load(TRANCHES), "meta": {t["name"]: t for t in metadata["tasks"]}, "dataset": metadata["dataset"],
        "hashes": hashes,
        "auth": auth, "reconciliation": reconciliation, "usage_note": usage_note,
        "now": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    return context, list(finished.values())


def convert(tranche: str, machine: str, auth: dict, reconciliation: dict, usage_note: str | None = None, *, copy_trajectory: bool = False, dry_run: bool = False, out_root: Path = OUT_ROOT, runs: Path = RUNS, current_plan_sha256: str | None = None) -> dict:
    tranches = load(TRANCHES)
    if not tranches["tranches"][tranche].get("counts_toward_study"):
        raise SystemExit(f"{tranche} qualifies the lifecycle and does not count toward the study; it stays out of run records")
    if reconciliation.get("status") != "reconciled":
        raise SystemExit(f"{tranche} is not reconciled: {reconciliation.get('reasons')}")
    context, events = context_for(tranche, machine, auth, reconciliation, usage_note, out_root)
    if auth.get("plan_sha256") != context["start"].get("plan_sha256"):
        raise SystemExit("The ledger was run under a different plan than the authorization approved")
    if current_plan_sha256 is not None and current_plan_sha256 != auth["plan_sha256"]:
        raise SystemExit("The current inputs give a different plan than the one executed; convert from the lab commit that ran it")
    counts = {"written": 0, "unchanged": 0, "completed": 0, "aborted": 0}
    for event in sorted(events, key=lambda e: e["trial"]):
        rid, files = build(event, context, trial_dir(event, context["out"]), copy_trajectory)
        counts[json.loads(files[RUN_JSON])["status"]] += 1
        if not dry_run:
            counts[write(rid, files, runs)] += 1
    return counts


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("convert")
    p.add_argument("--tranche", required=True, choices=sorted(load(TRANCHES)["tranches"]))
    p.add_argument("--machine", required=True)
    p.add_argument("--authorization", required=True, help="file name in authorizations/")
    p.add_argument("--costs", required=True, help="file name in billing/: the costs export accounting.py reconciles")
    p.add_argument("--usage", help="file name in billing/: usage export grouped by model, cited as model identity evidence")
    p.add_argument("--copy-trajectory", action="store_true", help="copy ATIF trajectories into the record instead of a pointer")
    p.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    auth = load(pick(AUTHORIZATIONS, args.authorization))
    if auth.get("tranche") != args.tranche:
        raise SystemExit("Authorization belongs to another tranche")
    events = accounting.finished_events(accounting.ledgers_for(args.tranche))
    current = plan(args.tranche, pick(HERE, auth["machines_file"]) if auth.get("machines_file") else None)
    expected = len(current["trials"])
    reconciliation = accounting.reconcile(events, expected, load(pick(BILLING, args.costs)), auth["openai_project_id"])
    reconciliation["costs_export_sha256"] = sha256_file(pick(BILLING, args.costs))
    usage_note = None
    if args.usage:
        usage = pick(BILLING, args.usage)
        usage_note = f"OpenAI usage export billing/{usage.name} (sha256 {sha256_file(usage)}) for the project"
    counts = convert(args.tranche, args.machine, auth, reconciliation, usage_note, copy_trajectory=args.copy_trajectory, dry_run=args.dry_run, current_plan_sha256=current["plan_sha256"])
    print(json.dumps(counts))
    if not args.dry_run:
        print("Next: node scripts/check.mjs && node scripts/status.mjs --write", file=sys.stderr)


if __name__ == "__main__":
    main()
