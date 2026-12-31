"""Reconstruct the exact materials for one recorded file exercise."""
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRATIONS = ("dispatch", "stream")
REPAIRS = ("bug1", "bug2", "bug3", "bug4")


def populate(workspace, entry):
    task = entry["task"]
    if task not in MIGRATIONS + REPAIRS:
        raise ValueError("Unknown file exercise")
    source = ROOT / "inputs" / task
    if task in REPAIRS:
        shutil.copytree(source, workspace, dirs_exist_ok=True)
        return
    size = entry["size"]
    sections = re.split(r"(?m)(?=^## \d\d-)", (source / "episode.md").read_text(encoding="utf-8"))
    modules = sorted((source / "src").glob("*.mjs"))
    if len(sections) != 9 or len(modules) != 8 or size not in (4, 6, 8):
        raise ValueError("Unexpected migration template")
    (workspace / "src").mkdir()
    for path, section in zip(modules[:size], sections[1:size + 1], strict=True):
        if path.name not in section.splitlines()[0]:
            raise ValueError("Module contract out of order")
        shutil.copyfile(path, workspace / "src" / path.name)
    shutil.copyfile(source / "check.mjs", workspace / "check.mjs")
    contract = "".join(sections[:size + 1]).rstrip() + "\n"
    (workspace / "episode.md").write_text(contract, encoding="utf-8")
