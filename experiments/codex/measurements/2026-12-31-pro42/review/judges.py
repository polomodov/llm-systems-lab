"""Compare the twelve completed judge answers with each other and a supplied key.

Run after independent grading: python3 review/judges.py reference-map.json
The key maps a–d to C1–C5 booleans. Missing or invalid answers are reported,
excluded from both denominators, and cause a nonzero exit.
"""

import argparse
import json
from itertools import combinations
from pathlib import Path


MODELS = ("astra", "sol", "terra")
CANDIDATES = "abcd"
CRITERIA = ("C1", "C2", "C3", "C4", "C5")
ATTEMPTS = Path(__file__).resolve().parents[1] / "attempts"


def validate_marks(marks):
    if not isinstance(marks, dict) or set(marks) != set(CRITERIA):
        raise ValueError("expected one mark for each of C1–C5")
    if any(type(value) is not bool for value in marks.values()):
        raise ValueError("marks must be JSON booleans")


def verdict(marks):
    return "pass" if all(marks.values()) else "fail"


def parse_answer(answer, candidate):
    if not isinstance(answer, dict) or answer.get("candidate") != candidate:
        raise ValueError("candidate does not match the attempt")
    rows = answer.get("criteria")
    if not isinstance(rows, list) or len(rows) != len(CRITERIA):
        raise ValueError("expected five criteria")
    marks = {}
    for row in rows:
        if not isinstance(row, dict) or row.get("id") not in CRITERIA:
            raise ValueError("unknown or missing criterion")
        evidence = row.get("evidence")
        if not isinstance(evidence, str) or not evidence.strip():
            raise ValueError(f"{row['id']} is missing evidence")
        marks[row["id"]] = row.get("value")
    validate_marks(marks)
    if answer.get("verdict") != verdict(marks):
        raise ValueError("verdict must be pass if and only if all five marks are true")
    return {key: marks[key] for key in CRITERIA}


def compare(left, right):
    shared = sorted(left.keys() & right.keys())
    differences = [
        f"{c}.{key}" for c in shared for key in CRITERIA if left[c][key] != right[c][key]
    ]
    verdict_differences = [c for c in shared if verdict(left[c]) != verdict(right[c])]
    total = len(shared) * len(CRITERIA)
    return {
        "criteria_agree": total - len(differences),
        "criteria_total": total,
        "criteria_disagree": differences,
        "verdicts_agree": len(shared) - len(verdict_differences),
        "verdicts_total": len(shared),
        "verdicts_disagree": verdict_differences,
    }


def score(reference, attempts=ATTEMPTS):
    if not isinstance(reference, dict) or set(reference) != set(CANDIDATES):
        raise ValueError("the key must contain candidates a, b, c and d")
    for marks in reference.values():
        validate_marks(marks)
    decisions = {model: {} for model in MODELS}
    errors = {}
    for model in MODELS:
        for candidate in CANDIDATES:
            attempt = f"J-{model}-{candidate}"
            try:
                raw = (attempts / attempt / "answer.json").read_text(encoding="utf-8")
                decisions[model][candidate] = parse_answer(json.loads(raw), candidate)
            except (OSError, ValueError) as error:
                errors[attempt] = error.strerror if isinstance(error, OSError) else str(error)

    return {
        "valid_answers": sum(map(len, decisions.values())),
        "errors": errors,
        "decisions": decisions,
        "verdicts": {
            model: {c: verdict(marks) for c, marks in answers.items()}
            for model, answers in decisions.items()
        },
        "pairwise": {
            f"{a}_vs_{b}": compare(decisions[a], decisions[b])
            for a, b in combinations(MODELS, 2)
        },
        "vs_reference": {model: compare(decisions[model], reference) for model in MODELS},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference_map", type=Path)
    args = parser.parse_args()
    try:
        result = score(json.loads(args.reference_map.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    raise SystemExit(1 if result["errors"] else 0)
