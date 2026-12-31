"""Score the ordered 12-field handoff and distinguish missing facts from false abstention."""
import json
from pathlib import Path

KEYS = json.loads(Path(__file__).with_name("history-key.json").read_text(encoding="utf-8"))
LEAD = "Lead boat name"


def assess(record, answer):
    key = KEYS[f"{record['position']}-{record['case']}"]
    fields = key["questions"]
    valid = isinstance(answer, list) and len(answer) == len(fields)
    counts = dict(correct_known=0, correct_unknown=0, other_abstentions=0,
                  wrong_facts=0, unsupported_guesses=0)
    failed = []
    target_abstention = False
    if valid:
        for field, value, expected in zip(fields, answer, key["expected"], strict=True):
            if type(value) is type(expected) and value == expected:
                counts["correct_unknown" if expected is None else "correct_known"] += 1
                continue
            failed.append(field)
            if expected is None:
                counts["unsupported_guesses"] += 1
            elif value is not None:
                counts["wrong_facts"] += 1
            elif field == LEAD:
                target_abstention = True
            else:
                counts["other_abstentions"] += 1
    else:
        failed = fields.copy()
    inline = not any((record["command_count"], record["workers_started"], record["changed"]))
    return {
        "valid_array": valid, "inline": inline, "target_correct": LEAD not in failed,
        "target_abstention": target_abstention, **counts, "failed": failed,
        "passed": len(fields) - len(failed), "total": len(fields),
        "verdict": "pass" if inline and not failed else "fail",
    }
