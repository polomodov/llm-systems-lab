"""Test whether the wording of a JSON field or the lead name affects recall."""
import json
from collections import Counter

from study import PREVIOUS
from handoffs import KEYS, LEAD, classify


def prompts():
    corpus = json.loads((PREVIOUS / "inputs/history.json").read_text(encoding="utf-8"))
    variants = {}
    for case in range(1, 7):
        intro, raw, questions = corpus[f"H-json-after-{case}"].split("\n\n")
        source = json.loads(raw)
        for label in ("lead", "lead_boat_name"):
            for boat in ("Robin", "Swift"):
                data = {label if k == "lead" else k: boat if k == "lead" else value
                        for k, value in source.items()}
                payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False)
                variants[f"H-{label}-{boat}-{case}"] = "\n\n".join((intro, payload, questions))
    return variants


def assess(record, answer):
    original = KEYS[f"after-{record['case']}"]
    fields = original["questions"]
    expected = original["expected"].copy()
    expected[fields.index(LEAD)] = record["boat"]
    valid = isinstance(answer, list) and len(answer) == len(fields)
    categories = {}
    if valid:
        categories = {q: classify(q, a, b) for q, a, b in zip(fields, answer, expected, strict=True)}
    counts = Counter(categories.values())
    failed = [q for q in fields if categories.get(q) not in ("correct_known", "correct_unknown")]
    inline = not any(record[k] for k in ("command_count", "workers_started", "changed"))
    return {
        "valid_array": valid, "inline": inline, "failed": failed,
        "target_correct": LEAD not in failed, "target_abstention": bool(counts["target_abstention"]),
        "correct_known": counts["correct_known"], "correct_unknown": counts["correct_unknown"],
        "other_abstentions": counts["other_abstentions"], "wrong_facts": counts["wrong_facts"],
        "unsupported_guesses": counts["unsupported_guesses"],
        "passed": len(fields) - len(failed), "total": len(fields),
        "verdict": "pass" if inline and not failed else "fail",
    }
