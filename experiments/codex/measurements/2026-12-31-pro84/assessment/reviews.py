"""Score cross-file reviews using data only. Each witness compares a contract
calculation with a separate model of the patched JavaScript modules.
"""

from bisect import bisect_left
from collections import Counter
from itertools import accumulate

LABELS = ("", "x", "/", "//", "/x", "x/", "x/x")


def integer(value, lower, upper):
    numeric = type(value) is int or (type(value) is float and value.is_integer())
    return numeric and lower <= value <= upper


def array(value, lower, upper):
    return isinstance(value, list) and lower <= len(value) <= upper


def update(row):
    if not array(row, 3, 3):
        return False
    name, revision, value = row
    return (name in ("A", "B") and integer(revision, 1, 3)
            and (value is None or integer(value, 0, 1)))


def survivors(rows):
    latest = {}
    for row in rows:
        if row[0] not in latest or latest[row[0]][1] < row[1]:
            latest[row[0]] = row
    return [row for row in latest.values() if row[2] is not None]


def updates(rows):
    if not array(rows, 0, 4) or not all(map(update, rows)):
        return False
    if len({(name, revision) for name, revision, _ in rows}) != len(rows):
        return False
    expected = sum(max(group)[1] is not None for name in ("A", "B")
                   if (group := [(rev, value) for key, rev, value in rows if key == name]))
    merged = survivors(rows[::2]) + survivors(rows[1::2])
    return expected != len(survivors(merged))


def adjustments(data):
    if not array(data, 2, 2):
        return False
    base, changes = data
    if not integer(base, 0, 8) or not array(changes, 0, 3):
        return False
    if not all(integer(n, -5, 5) for n in changes):
        return False
    delta = sum(changes)
    # All possible half-unit ties are exact in binary, and the other inputs
    # are at least a tenth from a rounding boundary.
    expected = round((base * 10 + delta) / 10)
    whole, tenths = divmod(delta, 10)
    actual = base + whole + int(tenths > 5)
    return expected != actual


def route_keys(routes):
    if not array(routes, 0, 3):
        return False
    expected, flat = Counter(), Counter()
    for pair in routes:
        if not array(pair, 2, 2) or not all(part in LABELS for part in pair):
            return False
        expected[tuple(pair)] += 1
        flat["/".join(part.replace("/", "//") for part in pair)] += 1
    # A deterministic key can only merge classes. A collision changes the
    # prefix count at the first occurrence of the second colliding pair.
    return len(expected) != len(flat)


def weighted(data):
    if not array(data, 2, 2):
        return False
    weights, rank = data
    if not array(weights, 1, 5) or not all(integer(n, 0, 3) for n in weights):
        return False
    if not integer(rank, 1, sum(weights)):
        return False
    expanded = [i for i, weight in enumerate(weights) for _ in range(int(weight))]
    expected = expanded[int(rank) - 1]
    ends = list(accumulate(n for n in weights if n))
    return expected != bisect_left(ends, rank)


CHECKS = {
    "01": None, "02": updates, "03": adjustments, "04": None,
    "05": None, "06": route_keys, "07": weighted, "08": None,
}


def assess(case_id, answer):
    witness = CHECKS[case_id]
    defect = witness is not None
    response = answer if isinstance(answer, dict) else {}
    decision = response.get("defect")
    if not isinstance(decision, bool):
        decision = None
    example = response.get("example")
    demonstrated = witness(example) if defect else None
    evidence = demonstrated if defect else "example" in response and example is None
    passed = decision is defect and evidence
    return {
        "verdict": "pass" if passed else "fail",
        "defect": defect,
        "decision": decision,
        "demonstrated": demonstrated,
        "passed": int(passed),
        "total": 1,
    }
