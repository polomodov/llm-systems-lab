"""Score the ordered 12-field handoff and distinguish missing facts from false abstention."""
import json
from pathlib import Path

KEYS = json.loads(Path(__file__).with_name("history-key.json").read_text(encoding="utf-8"))
LEAD = "Lead boat name"


def classify(field, value, expected):
    if expected is None:
        return "correct_unknown" if value is None else "unsupported_guesses"
    if value is None:
        return "target_abstention" if field == LEAD else "other_abstentions"
    if type(value) is type(expected) and value == expected:
        return "correct_known"
    return "wrong_facts"


def assess(record, answer):
    key = KEYS[f"{record['position']}-{record['case']}"]
    fields = key["questions"]
    valid = isinstance(answer, list) and len(answer) == len(fields)
    counts = {
        "correct_known": 0, "correct_unknown": 0, "other_abstentions": 0,
        "wrong_facts": 0, "unsupported_guesses": 0, "target_abstention": 0,
    }
    failed = []
    if valid:
        for field, value, expected in zip(fields, answer, key["expected"], strict=True):
            category = classify(field, value, expected)
            counts[category] += 1
            if category not in ("correct_known", "correct_unknown"):
                failed.append(field)
    else:
        failed = fields.copy()
    target_abstention = bool(counts.pop("target_abstention"))
    inline = not any((record["command_count"], record["workers_started"], record["changed"]))
    return {
        "valid_array": valid, "inline": inline, "target_correct": LEAD not in failed,
        "target_abstention": target_abstention, **counts, "failed": failed,
        "passed": len(fields) - len(failed), "total": len(fields),
        "verdict": "pass" if inline and not failed else "fail",
    }
