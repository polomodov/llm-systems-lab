"""Write tb2-metadata.json: the Terminal-Bench 2.0 task list as pinned Harbor sees it.

Network step, run once by the operator; the committed JSON is what every other script reads.
It reads public task metadata only (task.toml), never a task's tests or solution.

    python snapshot.py

Inputs live at fixed places in the ignored .cache/tb2-snapshot/ of this repository:
harbor/ (checkout at the locked commit), terminal-bench-2/ (checkout at the registry commit)
and, optionally, images.json, a {task: {image, digest, platforms}} map resolved from Docker Hub.
"""

import argparse
import json
import subprocess
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCK = HERE.parent / "harbor-interop" / "lock.json"
DATASET = ("terminal-bench", "2.0")
INPUTS = ROOT / ".cache" / "tb2-snapshot"
OUT = HERE / "tb2-metadata.json"


def git_head(checkout: Path) -> str:
    if not (checkout / ".git").exists():
        raise SystemExit(f"{checkout.relative_to(ROOT)} is not a git checkout")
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
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    images_file = INPUTS / "images.json"
    images = json.loads(images_file.read_text()) if images_file.exists() else {}
    OUT.write_text(json.dumps(build(INPUTS / "harbor", INPUTS / "terminal-bench-2", images), indent=1) + "\n")
    print(f"Wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
