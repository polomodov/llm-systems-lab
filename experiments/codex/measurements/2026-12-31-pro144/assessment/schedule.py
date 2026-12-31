"""Construct the ordered treatment matrix for the signed-in follow-up."""
from itertools import product

MODELS = {"astra": "gpt-6.3-astra", "sol": "gpt-6.2-sol", "terra": "gpt-6.1-terra"}
TEAMS = {"solo": 0, "two": 2, "adjacent": 4, "interleaved": 4}
TASKS = ["dispatch", "stream"]


def rotate(items, offset):
    offset %= len(items)
    return items[offset:] + items[:offset]


def entry(name, task, repeat, model="sol", **details):
    return {"id": name, "task": task, "model": MODELS[model], "effort": "medium",
            "repeat": repeat, **details}


def delegation_assignments():
    for i in range(3):
        for task in rotate(TASKS, i):
            for mode in rotate(list(TEAMS), i + 2 * TASKS.index(task)):
                workers = TEAMS[mode]
                name = f"D-{workers}-{mode}-{task}-{i + 1}"
                yield entry(name, task, i + 1, workers=workers, strategy=mode, size=8)


def repair_assignments():
    for i in range(2):
        for case in rotate(list(range(1, 7)), 3 * i):
            for m in rotate(list(MODELS), case + i - 1):
                yield entry(f"B-{m}-{case}-{i + 1}", f"bug{case}", i + 1, m)


def review_assignments():
    for case in [1, 8, 3, 10, 5, 12, 7, 2, 9, 4, 11, 6]:
        for m in rotate(list(MODELS), case - 1):
            yield entry(f"R-{m}-{case:02}", "reviews", 1, m, case=case)


def handoff_assignments():
    treatments = list(product(["lead", "lead_boat_name"], ["Robin", "Swift"]))
    for i in range(2):
        for case in rotate(list(range(1, 7)), 3 * i):
            for key, boat in rotate(treatments, case - 1 + 2 * i):
                name = f"H-{key}-{boat}-{case}-{i + 1}"
                yield entry(name, "history", i + 1, case=case, field=key, boat=boat)


def assignments():
    yield from delegation_assignments()
    yield from repair_assignments()
    yield from review_assignments()
    yield from handoff_assignments()


def groups(record, names):
    k = record["workers"]
    if not k:
        return []
    if record["strategy"] == "interleaved":
        return [names[i::k] for i in range(k)]
    width = len(names) // k
    return [names[i:i + width] for i in range(0, len(names), width)]
