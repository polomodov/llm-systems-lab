# Evidence and offline replay

This study extends the [144-run archive](../2026-12-31-pro144/README.md). The [ordered plan](plan.json) and [protocol](protocol.md) were recorded before launch. The [H](freeze-H.json) and [R](freeze-R.json) snapshots hash the plan, protocol, [original design](frozen/assessment/design.py.txt), inputs and scoring dependencies at each batch start. Their file paths are relative to the parent measurements directory. Keep the 72-, 144- and 108-run studies together.

After collection we named the delimiters used to reverse file order in the [maintained design](assessment/design.py). The verifier checks the original file against both launch snapshots and compares the maintained code's assignments and prompts with the plan and all 72 saved requests. The [manifest](SHA256SUMS) covers both versions.

## Reproduce the scores

From the repository root, run the following command using the pinned Python.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro72/assessment/verify.py --replay
```

The [verifier](assessment/verify.py) checks the manifest, launch snapshots, assignment sequence, distinct leads, CLI options, full prompts, time intervals, event counts, token totals, CSV and changes in account usage. With `--replay` it also recomputes all evaluations. This command works offline without starting Codex or re-executing submitted code. It cannot reproduce timing, provider routing or account activity.

## What one row means

Each [CSV row](results.csv) maps to `attempts/<id>/`. Each fresh, ephemeral Codex CLI session received one prompt on standard input, with medium effort and ChatGPT sign-in. The CLI ran in an empty read-only workspace. Delegation, web search, plugins, apps, hooks, saved memories and project instructions were disabled. The model was told to use only the inline prompt.

- `run.json` records the selector, version, argument list, timestamps, token counters and digests. The private output path is replaced by `<answer>`. The input digest identifies the complete previous source collection. The prompt digest identifies the exact request, including the order of the diff blocks.
- `handoff.md` or `review.md` contains the prompt. The collector saves parsed JSON when possible, removing optional Markdown fences and private workspace prefixes. `evaluation.json` holds the independent score. No response was replaced.
- `events.jsonl` preserves an index of CLI events. Thread identifiers and commands are hashed. The raw trace and answer hashes refer to private originals. Internal model turns and exact backend model IDs are unverified.
- One wave contains two concurrent model requests in H and three in R. Each wave finishes before the next starts. Ordering inside a wave can differ from the plan's row order. Summed CLI time includes the overlap. Neither the wall times nor lead token counts are a direct measure of billing.
- The [usage record](usage-deltas.json) reports the differences between three shared Codex account samples at second resolution. The verifier checks that these intervals cover the runs and that the arithmetic is consistent. Rounding, concurrent activity and delayed charges preclude per-run attribution. Unknown credit and dollar charges stay null in JSON and blank in CSV.

## H · name recall

The [original 24 prompts](../2026-12-31-pro144/inputs/history.json) are reused verbatim with the same prefix. Both requested selectors receive each survey, field name and boat name combination once. The [scorer](../2026-12-31-pro144/assessment/names.py) compares 12 typed answers. It distinguishes a null in place of a known name from a wrong name, a missing fact elsewhere and a guess about an unavailable fact. Sol results from the previous study are historical comparisons with two repetitions.

## R · review order

The [prior patch set](../2026-12-31-pro144/inputs/reviews.json) supplies four three-file diffs. Each selector sees both presentations of each patch. The transformation reverses only the three complete file blocks. File contents, diff sides, instructions and answer requirements remain identical. Both voucher patches appear in original order first. Both undo patches appear in reversed order first. This balances presentation order across each selector's eight requests, with a fixed sequence inside each topic.

| Topic | Defective | Clean | Valid inputs per patch | Inputs exposing the defect |
| --- | --- | --- | ---: | ---: |
| Voucher combinations | 01 | 09 | 2,728 | 4 |
| Undo history | 04 | 12 | 3,906 | 24 |

The [review grader](../2026-12-31-pro144/assessment/reviews.py) checks the exact decision and a valid example for each reported defect. A clean decision must have a null example. The [prior exhaustive comparisons](../2026-12-31-pro144/assessment/review-controls.json) establish the reference answers. The [earlier replay command](../2026-12-31-pro144/EVIDENCE.md) can recompute the sets of counterexamples on an isolated macOS host.
