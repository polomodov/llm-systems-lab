"""Generate matched conditions without editing the earlier study."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT.parent / "2026-12-31-pro144"
sys.path.insert(0, str(SOURCE / "assessment"))
from schedule import MODELS, rotate
from study import evaluate

CASES = (1, 12, 9, 4)
WIDTH = {"H": 2, "R": 3}
FILE_HEADER = "\n\n--- a/"
QUESTION_PREFIX = "\n\nDoes the patched package"


def assignments():
    conditions = [("lead", "Robin"), ("lead_boat_name", "Robin"),
                  ("lead", "Swift"), ("lead_boat_name", "Swift")]
    for i, case in enumerate((5, 1, 2, 3, 4, 6)):
        for field, boat in rotate(conditions, i):
            for model in rotate(["astra", "terra"], i):
                yield {"id": f"H-{field}-{boat}-{case}-{model}", "case": case,
                       "task": "history", "model": MODELS[model], "effort": "medium",
                       "repeat": 1, "field": field, "boat": boat}
    for i in range(2):
        for j, case in enumerate(CASES):
            order = ("original", "reversed")[(i + j) % 2]
            for model in rotate(list(MODELS), i + j):
                yield {"id": f"R-{model}-{case:02}-{order}", "case": case,
                       "task": "reviews", "model": MODELS[model], "effort": "medium",
                       "repeat": 1, "order": order}


def reverse_files(prompt):
    prefix, body = prompt.split(FILE_HEADER, 1)
    diff, question = body.rsplit(QUESTION_PREFIX, 1)
    parts = diff.split(FILE_HEADER)
    if len(parts) != 3:
        raise ValueError("Expected three complete file diffs")
    return FILE_HEADER.join([prefix, *reversed(parts)]) + QUESTION_PREFIX + question


def material(record):
    path = SOURCE / "inputs" / (record["task"] + ".json")
    data = json.loads(path.read_text(encoding="utf-8"))
    if record["task"] == "history":
        return data[record["id"].rsplit("-", 1)[0]]
    prompt = data[f"{record['case']:02}"]
    return reverse_files(prompt) if record["order"] == "reversed" else prompt
