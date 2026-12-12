"""W0's free checks on the machine that will run W0. No model request is made.

    python freechecks.py --machine ryzen            # write configs, run Harbor, judge the results
    python freechecks.py --machine ryzen --dry-run  # only write the job configs

Three checks from W0.md, on the five W0 tasks, each as its own Harbor job:

    oracle          Harbor's oracle agent: every task must give reward 1 (task, image and verifier work)
    nop             Harbor's nop agent: every task must give reward 0 (a verifier that always passes is caught)
    install-<name>  each harness with install_only on one task: setup ends without an exception and the
                    reported version equals the pin in experiments/<name>/harness.json

The image prefetch (`launcher.py prefetch --tranche W0 --machine <name>`) comes first. OPENAI_API_KEY is
removed from Harbor's environment here, so no check can reach a paid model by mistake.
Output: .cache/tb2-2026-12/freechecks/<machine>/<check>/ and a report.json there.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from launcher import ENV_PASSTHROUGH, OUT_ROOT, ROOT, SUBSET, TRANCHES, harness_version, load, task_meta

EXPECTED_REWARD = {"oracle": 1.0, "nop": 0.0}
MACHINE_NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,31}$")


def task_entry(meta: dict, dataset: dict) -> dict:
    return {"path": meta["path"], "git_url": dataset["git_url"], "git_commit_id": dataset["git_commit_id"]}


def configs(jobs_dir: Path) -> dict[str, dict]:
    """Job configs by check name; the shapes follow launcher.job_config."""
    tranches, meta = load(TRANCHES), task_meta()
    dataset = load(ROOT / "experiments" / "common" / "tb2-2026-12" / "tb2-metadata.json")["dataset"]
    tasks = load(SUBSET)["w0"]["tasks"]
    base = {"jobs_dir": str(jobs_dir), "n_attempts": 1, "quiet": True, "retry": {"max_retries": 0}}
    out = {}
    for agent in EXPECTED_REWARD:
        out[agent] = {**base, "job_name": agent, "n_concurrent_trials": len(tasks), "agents": [{"name": agent}], "tasks": [task_entry(meta[t], dataset) for t in tasks]}
    first = min(tasks)
    model = tranches["models"]["sol"]["harbor_model"]
    for name, harness in tranches["harnesses"].items():
        out[f"install-{name}"] = {
            **base, "job_name": f"install-{name}", "n_concurrent_trials": 1, "install_only": True,
            "agents": [{"name": harness["harbor_agent"], "model_name": model, "kwargs": {"version": harness_version(harness), **harness["kwargs"]}}],
            "tasks": [task_entry(meta[first], dataset)],
        }
    return out


def trial_results(jobs_dir: Path, job: str) -> list[dict]:
    return [load(path) for path in sorted((jobs_dir / job).glob("*/result.json"))]


def judge(check: str, results: list[dict], expected_trials: int, pins: dict[str, str]) -> list[str]:
    """Problems found in one check's trial results; empty means the check passed."""
    problems = [f"{check}: {len(results)} of {expected_trials} trial results"] if len(results) != expected_trials else []
    for result in results:
        task = result.get("task_name")
        exception = (result.get("exception_info") or {}).get("exception_type")
        if check in EXPECTED_REWARD:
            reward = ((result.get("verifier_result") or {}).get("rewards") or {}).get("reward")
            if exception or reward != EXPECTED_REWARD[check]:
                problems.append(f"{check}/{task}: reward {reward}, exception {exception}; expected reward {EXPECTED_REWARD[check]}")
            continue
        name = check.removeprefix("install-")
        version = (result.get("agent_info") or {}).get("version")
        if exception or version != pins[name]:
            problems.append(f"{check}/{task}: version {version!r}, exception {exception}; expected version {pins[name]!r}")
    return problems


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--machine", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if not MACHINE_NAME.match(args.machine):
        raise SystemExit("--machine must be a short lowercase name such as ryzen")
    harbor = shutil.which("harbor")
    if not harbor and not args.dry_run:
        raise SystemExit("harbor is not on PATH; install it as docs/harbor.md describes")
    out = OUT_ROOT / "freechecks" / args.machine
    jobs_dir = out / "jobs"
    env = {k: os.environ[k] for k in ENV_PASSTHROUGH if k in os.environ}
    pins = {name: harness_version(h) for name, h in load(TRANCHES)["harnesses"].items()}
    report = {}
    for check, config in configs(jobs_dir).items():
        path = out / check / "config.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(config, indent=1))
        if args.dry_run:
            continue
        if (jobs_dir / check).exists():
            raise SystemExit(f"{jobs_dir / check} exists; move it away to rerun this check")
        with (out / check / "harbor.log").open("w") as log:
            code = subprocess.run([harbor, "run", "-c", str(path), "--yes"], stdout=log, stderr=subprocess.STDOUT, env=env, check=False).returncode
        problems = judge(check, trial_results(jobs_dir, check), len(config["tasks"]), pins)
        report[check] = {"harbor_exit": code, "passed": not problems, "problems": problems}
    if args.dry_run:
        print(f"Configs written under {out}")
        return
    (out / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    raise SystemExit(0 if all(r["passed"] for r in report.values()) else 1)


if __name__ == "__main__":
    main()
