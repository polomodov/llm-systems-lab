"""Grade matched three-file reviews against exhaustive before/after comparisons."""
import json
from pathlib import Path

CONTROLS = json.loads(Path(__file__).with_name("review-controls.json").read_text(encoding="utf-8"))
WITNESSES = {
    key: frozenset(tuple(row) for row in control["counterexamples"])
    for key, control in CONTROLS.items()
}


def integer(value):
    # JSON true and false would otherwise compare equal to 1 and 0 in Python.
    return type(value) is int or (isinstance(value, float) and value.is_integer())


def assess(record, answer):
    key = f"{record['case']:02d}"
    examples = WITNESSES[key]
    control = CONTROLS[key]
    defective = control["defective"]
    if len(examples) != control["changed"] or bool(examples) != defective:
        raise ValueError(f"Inconsistent control for review {key}")

    fields = answer if isinstance(answer, dict) else {}
    decision = fields.get("defect")
    flagged = decision if isinstance(decision, bool) else None
    example = fields.get("example")
    complete = fields.keys() == {"defect", "example"} and flagged is not None
    if flagged:
        shape = isinstance(example, list) and all(map(integer, example))
        valid = shape and tuple(example) in examples
    else:
        shape = example is None
        valid = None
    inline = not any((record["command_count"], record["workers_started"], record["changed"]))
    evidence = not defective or valid is True
    passed = inline and complete and shape and flagged is defective and evidence
    return {
        "defective": defective, "flagged": flagged, "witness_valid": valid,
        "inline": inline, "format_valid": complete and shape,
        "passed": int(passed), "total": 1, "verdict": "pass" if passed else "fail",
    }
