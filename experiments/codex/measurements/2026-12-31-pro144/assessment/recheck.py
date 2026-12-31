"""Recompute each review's finite set of counterexamples from its three-file diff."""
import json
import os
import re
import subprocess
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory

from study import ROOT, prior

RUN = """
import { solve } from './index.mjs';
let text = '';
for await (const chunk of process.stdin) text += chunk;
const results = JSON.parse(text).map(row => solve(row));
console.log(JSON.stringify(results));
"""


def sequences(symbols, limit):
    for size in range(limit + 1):
        yield from product(symbols, repeat=size)


def vouchers(values):
    target, *cards = values
    return sum(sum(group) == target for k in range(len(cards) + 1) for group in combinations(cards, k))


def posters(values):
    row = list(range(5))
    for offset, reverse in zip(values[::2], values[1::2], strict=True):
        row = row[offset:] + row[:offset]
        if reverse:
            row.reverse()
    return row


def paths(values):
    candidates = [values[:column + 1] + values[3 + column:] for column in range(3)]
    return sum(all(path) and sum(path) % 2 == 0 for path in candidates)


def board(actions):
    back, forward = [], []
    color = 0
    for action in actions:
        if action == -1 and back:
            forward.append(color)
            color = back.pop()
        elif action == -2 and forward:
            back.append(color)
            color = forward.pop()
        elif action >= 0 and action != color:
            back.append(color)
            color = action
            forward.clear()
    return color


def gestures(values):
    symbols = [n for n in values if n]
    return sum(symbols[i:i + 3] == [2, 1, 2] for i in range(len(symbols)))


def shake(values):
    return sum((a - b) ** 2 for a, b in zip(values, values[1:])) >= 75


def domains():
    return {
        "vouchers": (vouchers, [(t, *cards) for t in range(1, 9) for cards in sequences(range(1, 5), 4)]),
        "posters": (posters, list(product(range(5), range(2), repeat=2))),
        "paths": (paths, list(product(range(3), repeat=6))),
        "board": (board, list(sequences(range(-2, 3), 5))),
        "gestures": (gestures, list(sequences(range(3), 7))),
        "shake": (shake, list(product(range(7), repeat=4))),
    }


def unpack(work, part, patched):
    old, new, header, *diff = part.splitlines()
    name = old.removeprefix("--- a/")
    if not re.fullmatch(r"[a-z]+\.mjs", name) or new != "+++ b/" + name:
        raise ValueError("Unexpected review path")
    match = re.fullmatch(r"@@ -1(?:,(\d+))? \+1(?:,(\d+))? @@", header)
    if not match or any(line[:1] not in {"+", "-", " "} for line in diff):
        raise ValueError("Expected a complete single hunk")
    omit = "-" if patched else "+"
    body = [line[1:] for line in diff if line[0] != omit]
    if len(body) != int(match.group(2 if patched else 1) or 1):
        raise ValueError("Incorrect hunk length")
    with (work / name).open("x", encoding="utf-8") as output:
        output.write("\n".join(body) + "\n")


def execute(prompt, inputs, patched):
    patch = prompt.split("The unified diffs show each file in full.\n\n")[1]
    parts = re.split(r"\n\n(?=--- a/)", patch.split("\n\nDoes the patched package")[0])
    if len(parts) != 3:
        raise ValueError("Expected three files")
    with TemporaryDirectory() as tmp:
        work = Path(tmp).resolve()
        for part in parts:
            unpack(work, part, patched)
        cmd = ["/usr/bin/sandbox-exec", "-p", prior.POLICY, "node", "--permission",
               "--allow-fs-read=.", "--disallow-code-generation-from-strings",
               "--input-type=module", "--eval", RUN]
        proc = subprocess.run(cmd, input=json.dumps(inputs), text=True, capture_output=True,
                              cwd=work, env={"PATH": os.environ["PATH"]}, check=True, timeout=30)
        return json.loads(proc.stdout)


def validate_reviews():
    inputs = json.loads((ROOT / "inputs/reviews.json").read_text(encoding="utf-8"))
    truth = json.loads((ROOT / "assessment/review-controls.json").read_text(encoding="utf-8"))
    examples = domains()
    pairs = {(row["topic"], row["defective"]) for row in truth.values()}
    if inputs.keys() != truth.keys() or len(inputs) != 12 or pairs != set(product(examples, [True, False])):
        raise ValueError("Review pairs are incomplete")
    for key, prompt in inputs.items():
        control = truth[key]
        oracle, rows = examples[control["topic"]]
        expected = [oracle(row) for row in rows]
        if json.dumps(execute(prompt, rows, False)) != json.dumps(expected):
            raise ValueError(f"Incorrect starting program in review {key}")
        outputs = execute(prompt, rows, True)
        wrong = {r for r, result, wanted in zip(rows, outputs, expected, strict=True)
                 if json.dumps(result) != json.dumps(wanted)}
        if wrong != set(map(tuple, control["counterexamples"])) or len(rows) != control["checked"]:
            raise ValueError(f"Incorrect review controls for {key}")
