"""Per-tranche spend accounting for the Terminal-Bench 2.0 study. No network access.

    python accounting.py summary --tranche W0
    python accounting.py reconcile --tranche W0 --authorization W0.json --costs costs-W0.json

Ledgers are read from .cache/tb2-2026-12/<tranche>/*/ledger.jsonl, the authorization from
authorizations/ and the costs export from billing/ in this directory.

`summary` totals the launcher ledgers (one per machine) by arm: trials, passes, infrastructure
errors, harness-reported cost, unknown cost and tokens.

`reconcile` compares that with the OpenAI organization costs export for the tranche's project.
The export is the JSON returned by GET /v1/organization/costs with group_by=project_id; how to
fetch it is in README.md. The tranche is reconciled when every trial has finished, the billed
amount for the project is known, and harness-reported cost (where reported) is within the
tolerance of the bill. Anything else is "open", and the next tranche must not start.
Billed spend is the number of record; harness-reported cost is a cross-check, never a substitute.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from launcher import AUTHORIZATIONS, BILLING, HERE as TOOLING, load, pick, plan

HERE = Path(__file__).resolve().parent
OUT_ROOT = HERE.parents[2] / ".cache" / "tb2-2026-12"
TOLERANCE = 0.10


def ledgers_for(tranche: str) -> list[Path]:
    return sorted((OUT_ROOT / tranche).glob("*/ledger.jsonl"))


def finished_events(paths: list[Path]) -> list[dict]:
    latest: dict[str, dict] = {}
    for path in paths:
        for line in path.read_text().splitlines():
            if line.strip():
                event = json.loads(line)
                if event.get("event") == "finished":
                    latest[event["trial"]] = event
    return list(latest.values())


TIMEOUTS = ("AgentTimeoutError", "VerifierTimeoutError")
TOKENS = (("n_input_tokens", "input_tokens"), ("n_cache_tokens", "cache_tokens"), ("n_output_tokens", "output_tokens"))
COUNTERS = ("trials", "passed", "infra_errors", "timeouts", "unknown_cost", "reported_cost_usd")


def empty_arm() -> dict:
    return {"trials": 0, "passed": 0, "infra_errors": 0, "timeouts": 0, "reported_cost_usd": 0.0, "unknown_cost": 0, "input_tokens": 0, "cache_tokens": 0, "output_tokens": 0}


def outcome(event: dict) -> str | None:
    """The error counter a trial adds to, or None for a trial that finished."""
    if event.get("status") == "finished":
        return None
    return "timeouts" if event.get("exception") in TIMEOUTS else "infra_errors"


def add(arm: dict, event: dict) -> None:
    arm["trials"] += 1
    arm["passed"] += int((event.get("reward") or 0) >= 1)
    counter = outcome(event)
    if counter:
        arm[counter] += 1
    if event.get("cost_usd") is None:
        arm["unknown_cost"] += 1
    else:
        arm["reported_cost_usd"] += event["cost_usd"]
    for source, target in TOKENS:
        arm[target] += event.get(source) or 0


def summarize(events: list[dict]) -> dict:
    arms: dict[str, dict] = defaultdict(empty_arm)
    for event in events:
        add(arms[f"{event['harness']}/{event['model']}"], event)
    for arm in arms.values():
        arm["reported_cost_usd"] = round(arm["reported_cost_usd"], 4)
    total = {k: sum(a[k] for a in arms.values()) for k in COUNTERS}
    total["reported_cost_usd"] = round(total["reported_cost_usd"], 4)
    return {"arms": dict(sorted(arms.items())), "total": total}


def billed_for_project(costs: dict, project_id: str) -> float:
    amount = 0.0
    for bucket in costs.get("data", []):
        for result in bucket.get("results", []):
            if result.get("project_id") == project_id:
                value = (result.get("amount") or {})
                if value.get("currency", "usd").lower() != "usd":
                    raise ValueError("Costs export is not in USD")
                amount += float(value.get("value", 0))
    return round(amount, 4)


def reconcile(events: list[dict], expected_trials: int, costs: dict, project_id: str) -> dict:
    summary = summarize(events)["total"]
    billed = billed_for_project(costs, project_id)
    reported = summary["reported_cost_usd"]
    reasons = []
    if summary["trials"] != expected_trials:
        reasons.append(f"{summary['trials']} of {expected_trials} trials finished")
    if costs.get("has_more"):
        reasons.append("costs export is paginated (has_more); fetch every page")
    if billed == 0 and summary["trials"]:
        reasons.append("no billed cost for the project yet; billing can lag, fetch again later")
    if summary["unknown_cost"] == 0 and billed and abs(reported - billed) > TOLERANCE * billed:
        reasons.append(f"harness-reported ${reported} differs from billed ${billed} by more than {TOLERANCE:.0%}")
    return {
        "project_id": project_id,
        "billed_usd": billed,
        "reported_usd": reported,
        "unknown_cost_trials": summary["unknown_cost"],
        "trials": summary["trials"],
        "expected_trials": expected_trials,
        "status": "open" if reasons else "reconciled",
        "reasons": reasons,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("summary", "reconcile"):
        p = sub.add_parser(name)
        p.add_argument("--tranche", required=True, choices=sorted(load(TOOLING / "tranches.json")["tranches"]))
        if name == "reconcile":
            p.add_argument("--authorization", required=True, help="file name in authorizations/")
            p.add_argument("--costs", required=True, help="file name in billing/")
    args = parser.parse_args()
    events = finished_events(ledgers_for(args.tranche))
    if args.command == "summary":
        print(json.dumps(summarize(events), indent=1))
        return
    auth = load(pick(AUTHORIZATIONS, args.authorization))
    if auth["tranche"] != args.tranche:
        raise SystemExit("Authorization belongs to another tranche")
    expected = len(plan(args.tranche, pick(TOOLING, auth["machines_file"]) if auth.get("machines_file") else None)["trials"])
    result = reconcile(events, expected, load(pick(BILLING, args.costs)), auth["openai_project_id"])
    print(json.dumps(result, indent=1))
    raise SystemExit(0 if result["status"] == "reconciled" else 1)


if __name__ == "__main__":
    main()
