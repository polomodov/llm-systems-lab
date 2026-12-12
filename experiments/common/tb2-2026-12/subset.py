"""Draw the WP3 study subset and the W0 qualification tasks from tb2-metadata.json.

Offline and deterministic. The draw is fixed by a seed string written here before any run:

- Study subset: 40 of the 89 tasks, stratified by the benchmark's difficulty label with
  largest-remainder allocation (easy 2, medium 25, hard 13). Within each stratum tasks are
  ranked by sha256(seed + name) and the first k are taken.
- W0 qualification: 5 tasks drawn the same way from the 49 tasks outside the subset, so
  qualification never touches a study task: 1 easy, 2 medium, 2 hard, restricted to tasks
  whose agent timeout is at most 1,800 s to bound the cost of a failed lifecycle.

    python subset.py           # rewrite subset.json
    python subset.py --check   # fail if subset.json differs from a fresh draw
"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
METADATA = HERE / "tb2-metadata.json"
OUT = HERE / "subset.json"

SEED = "llm-systems-lab/WP3/terminal-bench-2.0/subset/v1"
SUBSET_SIZE = 40
W0_QUOTA = {"easy": 1, "medium": 2, "hard": 2}
W0_MAX_AGENT_TIMEOUT_SEC = 1800
DIFFICULTIES = ("easy", "medium", "hard")


def rank(seed: str, name: str) -> str:
    return hashlib.sha256(f"{seed}|{name}".encode()).hexdigest()


def allocate(counts: dict[str, int], size: int) -> dict[str, int]:
    """Largest-remainder proportional allocation; ties go to the stratum named first."""
    total = sum(counts.values())
    if not 0 < size <= total:
        raise ValueError("size must be between 1 and the number of tasks")
    exact = {k: counts[k] * size / total for k in DIFFICULTIES if k in counts}
    quota = {k: int(v) for k, v in exact.items()}
    order = sorted(exact, key=lambda k: (-(exact[k] - quota[k]), DIFFICULTIES.index(k)))
    for k in order[: size - sum(quota.values())]:
        quota[k] += 1
    return quota


def take(tasks: list[dict], quota: dict[str, int], seed: str) -> list[dict]:
    chosen = []
    for difficulty in DIFFICULTIES:
        pool = sorted((t for t in tasks if t["difficulty"] == difficulty), key=lambda t: rank(seed, t["name"]))
        need = quota.get(difficulty, 0)
        if len(pool) < need:
            raise ValueError(f"Stratum {difficulty} has {len(pool)} tasks, needs {need}")
        chosen += pool[:need]
    return sorted(chosen, key=lambda t: t["name"])


def summary(tasks: list[dict]) -> dict:
    timeouts = [t["agent_timeout_sec"] for t in tasks]
    return {
        "n": len(tasks),
        "by_difficulty": dict(sorted(Counter(t["difficulty"] for t in tasks).items())),
        "by_category": dict(sorted(Counter(t["category"] for t in tasks).items())),
        "agent_timeout_sec": {"sum": sum(timeouts), "max": max(timeouts), "over_1800": sum(x > 1800 for x in timeouts)},
    }


def draw(metadata: dict) -> dict:
    tasks = metadata["tasks"]
    counts = Counter(t["difficulty"] for t in tasks)
    quota = allocate(counts, SUBSET_SIZE)
    subset = take(tasks, quota, SEED)
    names = {t["name"] for t in subset}
    rest = [t for t in tasks if t["name"] not in names and t["agent_timeout_sec"] <= W0_MAX_AGENT_TIMEOUT_SEC]
    w0 = take(rest, W0_QUOTA, SEED + "/w0")
    return {
        "schema_version": 1,
        "seed": SEED,
        "method": __doc__.split("\n\n")[1].strip(),
        "dataset": metadata["dataset"],
        "metadata_sha256": hashlib.sha256(METADATA.read_bytes()).hexdigest(),
        "population": summary(tasks),
        "subset": {"quota": quota, **summary(subset), "tasks": [t["name"] for t in subset]},
        "w0": {"quota": W0_QUOTA, "max_agent_timeout_sec": W0_MAX_AGENT_TIMEOUT_SEC, **summary(w0), "tasks": [t["name"] for t in w0]},
    }


def render(result: dict) -> str:
    return json.dumps(result, indent=1) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = render(draw(json.loads(METADATA.read_text())))
    if args.check:
        if not OUT.exists() or OUT.read_text() != text:
            raise SystemExit("subset.json does not match a fresh draw; rerun subset.py and review the diff")
        print("subset.json matches the seeded draw")
        return
    OUT.write_text(text)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
