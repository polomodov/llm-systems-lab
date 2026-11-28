"""Batch launcher for the Terminal-Bench 2.0 tranches (W0-W4) under pinned Harbor.

Each trial is its own Harbor job with one trial and no retries. The launcher owns everything
across trials: which trial goes next, how many run at once on this machine, and when to stop.

    python launcher.py plan --tranche W0 --machines machines.json [--machine ryzen]
    python launcher.py prefetch --tranche W0 --machines machines.json --machine ryzen
    python launcher.py run --tranche W0 --machines machines.json --machine ryzen \
        --authorization authorizations/W0.json

`plan` and `prefetch` make no model request. `run` refuses to start without an authorization
file whose plan hash, tranche, cap and expiry match; see README.md. Stop a running tranche by
creating the file STOP in its output directory: no new trial is admitted, running ones finish.

Order: trials are interleaved (repeat, then a seeded task order, then a rotated harness and
model order), so a tranche cut short by its cap leaves every arm with about the same coverage.

Machines: every trial of a task runs on the same machine, so the machine is nested in the
task and cannot be confused with a harness effect. Tasks are spread by their summed agent
timeouts over machine slots. A machine without native amd64 gets amd64-only tasks only if it
sets "emulate_amd64": true, and then every trial records that.

Spend admission: before a trial starts, observed cost of finished trials + a reserve for each
running trial + the reserve for the new one must stay within this machine's share of the cap.
A finished trial with unknown cost keeps its reserve. Three infrastructure errors in a row stop
admission (a revoked key, a rate limit or a broken image looks like that).
"""

import argparse
import asyncio
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TRANCHES = HERE / "tranches.json"
SUBSET = HERE / "subset.json"
METADATA = HERE / "tb2-metadata.json"
OUT_ROOT = ROOT / ".cache" / "tb2-2026-12"
ENV_PASSTHROUGH = ("PATH", "HOME", "LANG", "TMPDIR", "DOCKER_HOST", "DOCKER_CONTEXT", "DOCKER_CONFIG", "XDG_RUNTIME_DIR")
KEY_ENV = "OPENAI_API_KEY"
NON_INFRA_EXCEPTIONS = {"AgentTimeoutError", "VerifierTimeoutError"}
MAX_INFRA_STREAK = 3


@dataclass(frozen=True)
class Trial:
    id: str
    tranche: str
    harness: str
    model: str
    task: str
    repeat: int
    machine: str = ""


def load(path: Path) -> dict:
    return json.loads(path.read_text())


def seeded(seed: str, name: str) -> str:
    return hashlib.sha256(f"{seed}|{name}".encode()).hexdigest()


def harness_version(spec: dict) -> str:
    return load(ROOT / spec["pin"])["version"]


def task_meta() -> dict[str, dict]:
    return {t["name"]: t for t in load(METADATA)["tasks"]}


def expand(tranche_id: str, tranches: dict, subset: dict) -> list[Trial]:
    tranche = tranches["tranches"][tranche_id]
    unknown = [h for h in tranche["harnesses"] if h not in tranches["harnesses"]]
    if unknown:
        raise SystemExit(f"{tranche_id}: harness not fixed yet: {unknown}")
    tasks = sorted(subset[tranche["tasks"]]["tasks"], key=lambda t: seeded(subset["seed"] + "/order", t))
    arms = [(h, m) for m in tranche["models"] for h in tranche["harnesses"]]
    first = tranche.get("first_repeat", 1)
    trials = []
    for repeat in range(first, first + tranche["repeats"]):
        for index, task in enumerate(tasks):
            shift = (index + repeat) % len(arms)
            for harness, model in arms[shift:] + arms[:shift]:
                trials.append(Trial(f"{tranche_id}-{harness}-{model}-{task}-r{repeat}", tranche_id, harness, model, task, repeat))
    return trials


def assign_machines(trials: list[Trial], machines: list[dict], meta: dict) -> dict[str, str]:
    """Longest-processing-time assignment of whole tasks to machines, weighted by slots."""
    load_by_task: dict[str, float] = {}
    for trial in trials:
        load_by_task[trial.task] = load_by_task.get(trial.task, 0) + meta[trial.task]["agent_timeout_sec"]
    used = {m["name"]: 0.0 for m in machines}
    result = {}
    for task in sorted(load_by_task, key=lambda t: (-load_by_task[t], t)):
        platforms = meta[task].get("image_platforms") or ["linux/amd64"]
        eligible = [m for m in machines if m["platform"] in platforms or (m.get("emulate_amd64") and "linux/amd64" in platforms)]
        if not eligible:
            raise SystemExit(f"No machine can run {task} ({platforms})")
        best = min(eligible, key=lambda m: ((used[m["name"]] + load_by_task[task]) / m["slots"], m["name"]))
        used[best["name"]] += load_by_task[task]
        result[task] = best["name"]
    return result


def plan(tranche_id: str, machines_file: Path | None) -> dict:
    tranches, subset, meta = load(TRANCHES), load(SUBSET), task_meta()
    trials = expand(tranche_id, tranches, subset)
    machines = load(machines_file)["machines"] if machines_file else [{"name": "local", "slots": 6, "platform": "linux/amd64"}]
    where = assign_machines(trials, machines, meta)
    trials = [Trial(**{**asdict(t), "machine": where[t.task]}) for t in trials]
    tranche = tranches["tranches"][tranche_id]
    slots = {m["name"]: m["slots"] for m in machines}
    share = {}
    for name in slots:
        count = sum(t.machine == name for t in trials)
        share[name] = round(tranche["cap_usd"] * count / len(trials), 2)
    pins = {h: harness_version(tranches["harnesses"][h]) for h in tranche["harnesses"]}
    body = {
        "tranche": tranche_id,
        "harbor_commit": load(METADATA)["harbor"]["commit"],
        "dataset": load(METADATA)["dataset"],
        "harness_versions": pins,
        "models": {m: tranches["models"][m]["id"] for m in tranche["models"]},
        "machines": machines,
        "cap_usd": tranche["cap_usd"],
        "machine_cap_usd": share,
        "trials": [asdict(t) for t in trials],
    }
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    return {"plan_sha256": digest, **body}


def job_config(trial: Trial, tranches: dict, meta: dict, dataset: dict, jobs_dir: Path) -> dict:
    harness = tranches["harnesses"][trial.harness]
    model = tranches["models"][trial.model]
    task = meta[trial.task]
    return {
        "job_name": trial.id,
        "jobs_dir": str(jobs_dir),
        "n_attempts": 1,
        "n_concurrent_trials": 1,
        "quiet": True,
        "retry": {"max_retries": 0},
        "agents": [{
            "name": harness["harbor_agent"],
            "model_name": model["harbor_model"],
            "kwargs": {"version": harness_version(harness), **harness["kwargs"]},
        }],
        "tasks": [{"path": task["path"], "git_url": dataset["git_url"], "git_commit_id": dataset["git_commit_id"]}],
    }


def check_authorization(path: Path, current: dict, now: dt.datetime) -> dict:
    auth = load(path)
    problems = []
    if auth.get("tranche") != current["tranche"]:
        problems.append("tranche differs")
    if auth.get("plan_sha256") != current["plan_sha256"]:
        problems.append("plan_sha256 differs: the plan changed after approval")
    if not auth.get("approved_by") or not auth.get("approval_reference"):
        problems.append("approved_by and approval_reference are required")
    if not str(auth.get("openai_project_id", "")).startswith("proj_"):
        problems.append("openai_project_id must name the tranche's dedicated project")
    if not auth.get("api_key_id"):
        problems.append("api_key_id (the key's ID, never the key) is required")
    if float(auth.get("cap_usd", 0)) <= 0 or float(auth["cap_usd"]) > current["cap_usd"]:
        problems.append("cap_usd must be positive and not above the tranche cap")
    try:
        expires = dt.datetime.fromisoformat(auth["expires_at"])
        if expires.tzinfo is None or expires <= now:
            problems.append("authorization expired or has no time zone")
    except (KeyError, ValueError):
        problems.append("expires_at must be an ISO 8601 time with a zone")
    unresolved = [slot for slot, model in current["models"].items() if not model]
    if unresolved:
        problems.append(f"model not chosen yet: {unresolved}")
    if problems:
        raise SystemExit("Authorization refused: " + "; ".join(problems))
    return auth


def read_result(jobs_dir: Path, trial: Trial) -> dict:
    """Summarize the single trial's Harbor result.json; unknown stays None."""
    found = sorted((jobs_dir / trial.id).glob("*/result.json"))
    if not found:
        return {"status": "no_result", "exception": "NoResult", "cost_usd": None}
    data = load(found[0])
    agent = data.get("agent_result") or {}
    verifier = data.get("verifier_result") or {}
    exception = (data.get("exception_info") or {}).get("exception_type")
    rewards = verifier.get("rewards") or {}
    return {
        "status": "error" if exception else "finished",
        "exception": exception,
        "reward": rewards.get("reward"),
        "cost_usd": agent.get("cost_usd"),
        "n_input_tokens": agent.get("n_input_tokens"),
        "n_cache_tokens": agent.get("n_cache_tokens"),
        "n_output_tokens": agent.get("n_output_tokens"),
        "agent_version": (data.get("agent_info") or {}).get("version"),
        "started_at": data.get("started_at"),
        "finished_at": data.get("finished_at"),
        "result_path": str(found[0]),
    }


class Ledger:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, event: dict) -> None:
        event = {"at": dt.datetime.now(dt.UTC).isoformat(), **event}
        with self.path.open("a") as handle:
            handle.write(json.dumps(event, sort_keys=True) + "\n")

    def events(self) -> list[dict]:
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines() if line.strip()]

    def finished(self) -> dict[str, dict]:
        return {e["trial"]: e for e in self.events() if e["event"] == "finished"}


class Budget:
    def __init__(self, cap: float, reserve: dict[str, float], spent: float = 0.0):
        self.cap, self.reserve, self.spent, self.inflight = cap, reserve, spent, {}

    def admit(self, trial: Trial) -> bool:
        need = self.reserve[trial.model]
        if self.spent + sum(self.inflight.values()) + need > self.cap:
            return False
        self.inflight[trial.id] = need
        return True

    def settle(self, trial: Trial, cost: float | None) -> None:
        reserved = self.inflight.pop(trial.id)
        self.spent += reserved if cost is None else cost


async def harbor_runner(trial: Trial, config: dict, trial_dir: Path, harbor: str) -> int:
    trial_dir.mkdir(parents=True, exist_ok=True)
    config_path = trial_dir / "config.json"
    config_path.write_text(json.dumps(config, indent=1))
    env = {k: os.environ[k] for k in ENV_PASSTHROUGH if k in os.environ}
    env[KEY_ENV] = os.environ[KEY_ENV]
    with (trial_dir / "harbor.log").open("w") as log:
        process = await asyncio.create_subprocess_exec(harbor, "run", "-c", str(config_path), "--yes", stdout=log, stderr=subprocess.STDOUT, env=env)
        return await process.wait()


async def execute(current: dict, machine: str, out: Path, slots: int, runner=harbor_runner, harbor: str = "harbor") -> dict:
    tranches, meta = load(TRANCHES), task_meta()
    reserve = {k: float(v["reserve_per_inflight_usd"]) for k, v in tranches["models"].items()}
    ledger = Ledger(out / "ledger.jsonl")
    done = ledger.finished()
    spent = 0.0
    for event in done.values():
        spent += reserve[event["model"]] if event.get("cost_usd") is None else event["cost_usd"]
    budget = Budget(current["machine_cap_usd"][machine], reserve, spent)
    queue = [Trial(**t) for t in current["trials"] if t["machine"] == machine and t["id"] not in done]
    ledger.append({"event": "start", "machine": machine, "plan_sha256": current["plan_sha256"], "pending": len(queue), "resumed": len(done), "cap_usd": budget.cap})
    jobs_dir = out / "jobs"
    state = {"infra_streak": 0, "stop": None}
    semaphore = asyncio.Semaphore(slots)

    async def one(trial: Trial) -> None:
        try:
            config = job_config(trial, tranches, meta, current["dataset"], jobs_dir)
            code = await runner(trial, config, out / "trials" / trial.id, harbor)
            result = read_result(jobs_dir, trial)
            result["harbor_exit"] = code
        except Exception as error:  # a crashed runner is an infrastructure error, not a lost trial
            result = {"status": "error", "exception": type(error).__name__, "cost_usd": None}
        budget.settle(trial, result.get("cost_usd"))
        infra = result["status"] != "finished" and result.get("exception") not in NON_INFRA_EXCEPTIONS
        state["infra_streak"] = state["infra_streak"] + 1 if infra else 0
        if state["infra_streak"] >= MAX_INFRA_STREAK and not state["stop"]:
            state["stop"] = f"{MAX_INFRA_STREAK} infrastructure errors in a row"
        ledger.append({"event": "finished", "trial": trial.id, **asdict(trial), **result, "spent_usd": round(budget.spent, 4)})

    tasks = []
    for trial in queue:
        await semaphore.acquire()
        if (out / "STOP").exists() and not state["stop"]:
            state["stop"] = "STOP file"
        if not state["stop"] and not budget.admit(trial):
            state["stop"] = "spend cap would be exceeded"
        if state["stop"]:
            semaphore.release()
            break
        ledger.append({"event": "admitted", "trial": trial.id, "reserved_usd": budget.inflight[trial.id], "spent_usd": round(budget.spent, 4)})

        async def wrapped(t=trial):
            try:
                await one(t)
            finally:
                semaphore.release()

        tasks.append(asyncio.create_task(wrapped()))
    await asyncio.gather(*tasks)
    left = len(queue) - len(tasks)
    summary = {"event": "stop", "machine": machine, "reason": state["stop"] or "queue empty", "not_started": left, "spent_usd": round(budget.spent, 4)}
    ledger.append(summary)
    return summary


def prefetch(current: dict, machine: str, meta: dict) -> list[str]:
    """Pull each task image once and check it against the snapshot digest. No model request."""
    problems = []
    for task in sorted({t["task"] for t in current["trials"] if t["machine"] == machine}):
        image, digest = meta[task]["docker_image"], meta[task].get("image_digest")
        subprocess.run(["docker", "pull", "--platform", "linux/amd64", image], check=True)
        repo_digests = subprocess.run(["docker", "image", "inspect", "--format", "{{json .RepoDigests}}", image], check=True, capture_output=True, text=True).stdout
        if digest and digest not in repo_digests:
            problems.append(f"{task}: {image} no longer matches {digest}")
    return problems


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan", "prefetch", "run"):
        p = sub.add_parser(name)
        p.add_argument("--tranche", required=True)
        p.add_argument("--machines", type=Path)
        p.add_argument("--machine")
        if name == "plan":
            p.add_argument("--json", action="store_true", help="print the full plan with trials")
        if name == "run":
            p.add_argument("--authorization", type=Path, required=True)
            p.add_argument("--harbor", default=shutil.which("harbor") or "harbor")
            p.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    current = plan(args.tranche, args.machines)

    if args.command == "plan":
        if args.json:
            print(json.dumps(current, indent=1))
            return
        trials = current["trials"]
        print(f"{args.tranche}: {len(trials)} trials, cap ${current['cap_usd']}, plan_sha256 {current['plan_sha256']}")
        print("harness versions:", current["harness_versions"], "models:", current["models"])
        for machine in current["machine_cap_usd"]:
            mine = [t for t in trials if t["machine"] == machine]
            if args.machine and machine != args.machine:
                continue
            seconds = sum(task_meta()[t["task"]]["agent_timeout_sec"] for t in mine)
            print(f"  {machine}: {len(mine)} trials on {len({t['task'] for t in mine})} tasks, cap ${current['machine_cap_usd'][machine]}, agent-timeout sum {seconds / 3600:.1f} h")
        return

    if not args.machine:
        raise SystemExit("--machine is required")
    if args.command == "prefetch":
        problems = prefetch(current, args.machine, task_meta())
        print("\n".join(problems) or "All images present and matching the snapshot.")
        raise SystemExit(1 if problems else 0)

    check_authorization(args.authorization, current, dt.datetime.now(dt.UTC))
    if not os.environ.get(KEY_ENV):
        raise SystemExit(f"{KEY_ENV} for the tranche's project is not set")
    slots = {m["name"]: m["slots"] for m in current["machines"]}[args.machine]
    out = args.out or OUT_ROOT / args.tranche / args.machine
    summary = asyncio.run(execute(current, args.machine, out, slots, harbor=args.harbor))
    print(json.dumps(summary))


if __name__ == "__main__":
    main(sys.argv[1:])
