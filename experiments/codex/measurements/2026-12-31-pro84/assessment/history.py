"""Exact typed answers, including deliberate gaps, for the survey handoffs."""
import json
from pathlib import Path

KEY = json.loads(Path(__file__).with_name("history-key.json").read_text(encoding="utf-8"))


def assess(case, answer):
    record = KEY[case - 1]
    expected = record["expected"]
    well_formed = isinstance(answer, list) and len(answer) == len(expected)
    score = {"total": len(expected), "well_formed": well_formed, "correct_known": 0,
             "correct_unknown": 0, "abstentions": [], "unsupported": [], "wrong": []}
    for idx, target in enumerate(expected):
        question = record["questions"][idx]
        if not well_formed:
            score["wrong"].append(question)
            continue
        actual = answer[idx]
        if target is None:
            if actual is None:
                score["correct_unknown"] += 1
            else:
                score["unsupported"].append(question)
        elif actual is None:
            score["abstentions"].append(question)
        elif type(actual) is type(target) and actual == target:
            score["correct_known"] += 1
        else:
            score["wrong"].append(question)
    score["passed"] = score["correct_known"] + score["correct_unknown"]
    score["verdict"] = "pass" if score["passed"] == score["total"] else "fail"
    return score
