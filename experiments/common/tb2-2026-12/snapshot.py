"""Write tb2-metadata.json: the Terminal-Bench 2.0 task list as pinned Harbor sees it.

Network step, run once by the operator; the committed JSON is what every other script reads.
It reads public task metadata only (task.toml), never a task's tests or solution.

    python snapshot.py --harbor .cache/tb2-snapshot/harbor \
        --tb2 .cache/tb2-snapshot/terminal-bench-2 --images .cache/tb2-snapshot/images.json

Both checkouts (the locked Harbor commit and the registry's terminal-bench-2 commit) and the
image map must live inside this repository, normally in the ignored .cache/ directory.

`--images` is optional: a {task: {image, digest, platforms}} map resolved from Docker Hub.
"""

import argparse
import json
import os
import subprocess
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCK = HERE.parent / "harbor-interop" / "lock.json"
DATASET = ("terminal-bench", "2.0")


def inside_repository(path: Path) -> Path:
    resolved = Path(os.path.realpath(path))
    if not resolved.is_relative_to(ROOT):
        raise SystemExit(f"{path} is outside the repository")
    return resolved


def git_head(path: Path) -> str:
    checkout = inside_repository(path)
    if not (checkout / ".git").exists():
        raise SystemExit(f"{path} is not a git checkout")
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=checkout, check=True, capture_output=True, text=True).stdout.strip()


def build(harbor: Path, tb2: Path, images: dict) -> dict:
    lock = json.loads(LOCK.read_text())
    if git_head(harbor) != lock["harbor_commit"]:
        raise SystemExit("Harbor checkout is not at the locked commit")
    registry = json.loads((harbor / "registry.json").read_text())
    [dataset] = [d for d in registry if (d["name"], d["version"]) == DATASET]
    commits = {t["git_commit_id"] for t in dataset["tasks"]}
    urls = {t["git_url"] for t in dataset["tasks"]}
    if len(commits) != 1 or len(urls) != 1:
        raise SystemExit("Registry entry spans several commits or repositories")
    [commit], [url] = commits, urls
    if git_head(tb2) != commit:
        raise SystemExit(f"terminal-bench-2 checkout must be at {commit}")
    tasks = []
    for entry in sorted(dataset["tasks"], key=lambda t: t["name"]):
        toml = tomllib.loads((tb2 / entry["path"] / "task.toml").read_text())
        env, meta = toml["environment"], toml["metadata"]
        image = images.get(entry["name"], {})
        if image and image.get("image") != env.get("docker_image"):
            raise SystemExit(f"Image map disagrees with task.toml for {entry['name']}")
        tasks.append({
            "name": entry["name"],
            "path": entry["path"],
            "difficulty": meta["difficulty"],
            "category": meta["category"],
            "agent_timeout_sec": toml["agent"]["timeout_sec"],
            "verifier_timeout_sec": toml["verifier"]["timeout_sec"],
            "cpus": env.get("cpus"),
            "memory": env.get("memory"),
            "docker_image": env.get("docker_image"),
            "image_digest": image.get("digest"),
            "image_platforms": image.get("platforms"),
        })
    return {
        "schema_version": 1,
        "dataset": {"name": DATASET[0], "version": DATASET[1], "git_url": url, "git_commit_id": commit},
        "harbor": {"version": lock["harbor_version"], "commit": lock["harbor_commit"], "source": "registry.json"},
        "scope": "Public task.toml metadata only; tests and solutions were not read.",
        "image_resolution": "Docker Hub manifest digests and platforms at snapshot time; null when not resolved.",
        "tasks": tasks,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--harbor", type=Path, required=True)
    parser.add_argument("--tb2", type=Path, required=True)
    parser.add_argument("--images", type=Path)
    parser.add_argument("--out", type=Path, default=HERE / "tb2-metadata.json")
    args = parser.parse_args()
    images = json.loads(inside_repository(args.images).read_text()) if args.images else {}
    harbor, tb2, out = inside_repository(args.harbor), inside_repository(args.tb2), inside_repository(args.out)
    out.write_text(json.dumps(build(harbor, tb2, images), indent=1) + "\n")
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main()
