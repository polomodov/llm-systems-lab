# Evidence and offline checks

The unit of observation is one [planned assignment](plan.json). Every assignment starts a fresh lead thread. History exercises use a second CLI invocation to continue that thread or start a fresh one with a limited handoff. Native workers run only within the delegation assignments. Worker launches, second invocations, offline checks and the coordinating chat do not add to the 105 rows.

## Reproduce the scores

From the repository root, check record integrity, assignment order, prompt and input hashes, submissions, telemetry totals, the CSV and usage arithmetic.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro105/assessment/verify.py
```

To rerun the scorers, use macOS with `/usr/bin/sandbox-exec` and the pinned versions of Python and Node. The replay executes archived JavaScript. Review the code first and use an isolated machine with no sensitive files. The sandbox denies writes and network access but permits reads. Neither command starts Codex or requires an API key.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro105/assessment/verify.py --replay
```

Replay rebuilds a temporary workspace from the frozen inputs and recorded file contents, then compares each independent score to its saved JSON. Recovery replay checks the saved calls and outputs. Live model behavior, wall time, billing and service failures cannot be reproduced offline. The [checksums](SHA256SUMS) cover this directory except the manifest itself and Python bytecode caches.

The replay code was hardened after collection. The original inputs, submissions, results and usage records are unchanged. Review scoring compares five [static candidate functions](assessment/review-candidates.mjs) byte for byte with their original patch text before checking counterexamples. The scorer reads answers as JSON on stdin and returns only decision and scoring fields.

For generated tests, the [replay driver](assessment/mutation.py) checks the suite and reference against the approved SHA-256 values in the [mutation definitions](assessment/mutations.json). It stages copies in a private temporary directory. Each Node process uses file read permissions for the staged modules, disables code generation from strings and runs under the macOS sandbox. The runner loads the subject before it starts the suite. A broken subject or a process timeout cannot count as a detection.

Run the replay boundary tests with the same tools.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro105/assessment/test_replay.py
```

## Read an attempt

- [results.csv](results.csv) has one row per assignment in execution order. `passed` and `total` count the specific checks for that family. Avoid pooling those columns across exercises. A blank credit or dollar field means unavailable.
- In `attempts/<id>/run.json`, the requested selector, effort, sandbox, CLI version, settings, timestamps, prompt hashes and usage come from the launcher and the lead CLI. `<answer>` and `<session>` stand for a local output path and a private thread ID. Each stage reads its corresponding Markdown file on stdin. The committed [protocol](protocol.md) and [plan](plan.json) identify the design and base revision. Seed hashes for file exercises are per assignment.
- `events.jsonl` indexes CLI events by stage in order. Thread references are truncated SHA-256 digests. Shell commands are hashed. Raw traces, machine paths, private account samples and login details are excluded. Trace and raw response hashes are provenance pointers for the original operator. The manifest covers the published representation.
- `answer.txt` or `answer.json` stores the final answer with whitespace or JSON formatting normalized. `handoff.txt` preserves the intermediate text in H. `changes.json` stores final contents keyed by relative path for changed files. An absent file of changes means no file difference. `evaluation.json` holds the independent score. The solver's own description is not scored as evidence.
- The Node version in the plan applies to the **scorers**. An observed solver login shell reported Node 24.22.2 in [D-2-1](attempts/D-2-1/answer.txt). No independent per-shell version pin was enforced. The model selector is a request. Backend identity, complete worker usage, internal model turns and compactions are unavailable.

## Scoring by family

| IDs | Evidence for a full pass |
| --- | --- |
| R | [Check the decision](assessment/review.mjs) against the key. For a defective patch, also run the supplied valid counterexample against the candidate and an independent calculation. No style or prose score. |
| D | Pass all [migration checks](assessment/migration.mjs) with edits confined to the four source files. Report team counts separately using completed native spawn calls and worker completion events. The timing comparison requires both conditions. These events alone cannot prove concurrent execution or equal worker settings. |
| M, E | Score modules against the external [scheduler](assessment/scheduler.mjs), [ledger](assessment/ledger.mjs) or [query](assessment/query.mjs) checks. Only source module edits are accepted. A passing visible smoke test alone is insufficient. |
| H | Match all 12 answers in position after case and surrounding whitespace normalization. Counts compare by text value. [Check thread continuity](assessment/observations.py) against the assigned condition. Only the first 440 characters of a fresh handoff are supplied. A resumed thread still has the original conversation. |
| F | Verify the totals, reported errors, four successful reads in order, injected failure when applicable, and the six-call limit. The [local source](inputs/recovery/page.mjs) creates a real child-process timeout or emits a temporary error once. Its call log is the only allowed file change. |
| T | Only `test.mjs` may change. It must pass on the reference. [Run each mutant](assessment/mutants.mjs) in a fresh process and count only exceptions from suite evaluation. The full pass threshold is ten detections. A failed reference receives zero detections. |

## Time, tokens and credits

Wall seconds use a monotonic clock around the CLI, including startup, waits, worker orchestration and any retries inside the session. The two H stages are summed. Queue gaps and offline grading are excluded. Tokens sum lead `turn.completed` usage across stages. Cached input is part of input. Reasoning output is part of output. Uncached input is input less cached input. These figures cannot establish a dollar charge or full cost of a team.

[Account samples](usage-deltas.json) report the change between the pre-run reading and successive family boundaries. A positive credit difference is a balance decrease. Weekly usage is a difference of rounded percentages. Each interval may include other account activity, this coordinating session or delayed postings. No assignment-level credit charge was returned. No usage resets, purchases or API-key fallback were requested.

This is a separate signed-in observation alongside [the earlier 42](../2026-12-31-pro42/README.md). The registered task contracts, pinned harness and generated run counts remain unchanged.
