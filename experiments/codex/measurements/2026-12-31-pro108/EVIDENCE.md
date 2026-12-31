# How to inspect the 108 Codex runs

The [plan](plan.json) records the order, model selectors, settings and starting commit. Its [protocol](protocol.md) predates the first invocation. The launch snapshots for [delegation](freeze-D.json), [repair](freeze-B.json) and [handoffs](freeze-H.json) bind the materials and graders to their versions at batch start. They are local checksums with timestamps. They do not independently attest to the provider's billing or model routing.

## Launch sources and replay

After collection we made the string ordering explicit in four repair modules, clarified escaped strings and failure labels in the migration checks, and simplified handoff scoring. The [original modules](frozen/inputs/) and [original scorers](frozen/assessment/) are preserved byte for byte. The verifier checks them against the unchanged launch snapshots. The archive manifest covers both versions.

Replay checks that the maintained repair examples and the original seeds give identical case results. It restores the original source files before checking each recorded workspace and applying the submitted edits. The maintained graders must reproduce the entire saved evaluation for every assignment.

## Verify locally

Run the following command from the repository root with Python 3.12.12. It checks the [file manifest](SHA256SUMS), full assignment matrix, timing, separate lead threads, command flags, worker counts, hashes of the prompts and edits, CSV rows and arithmetic of the usage samples.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro108/assessment/verify.py
```

To rescore, inspect the submitted code first. Run the next command on an isolated macOS host with Node 24.13.1 and no sensitive files. It executes archived JavaScript. The [grader](assessment/grade.py) runs Node under `/usr/bin/sandbox-exec` with network and writes denied except for writes to `/dev/null`. Node permissions restrict reads to the source modules and, for B, the common scoring helper. These controls have limits. Use a disposable environment.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro108/assessment/verify.py --replay
```

Both commands work offline. Replay checks ten starting workspaces, rebuilds each submission in a temporary directory and compares the entire independent evaluation with the saved score. Model outputs, timings and account changes remain historical observations.

## Find a submission

Use the ID from [results.csv](results.csv) under `attempts/<id>/`. One row represents one invocation of a lead. Workers stay with their parent. For example, [D-4-dispatch-4-1](attempts/D-4-dispatch-4-1/run.json) has a [prompt](attempts/D-4-dispatch-4-1/solve.md), [event index](attempts/D-4-dispatch-4-1/events.jsonl), [changed source](attempts/D-4-dispatch-4-1/changes.json), [final answer](attempts/D-4-dispatch-4-1/answer.json) and [independent checks](attempts/D-4-dispatch-4-1/evaluation.json).

- The recorded CLI argument list uses `<answer>` for the private output path. The prompt on standard input is `solve.md`, `repair.md` or `handoff.md`. D uses persistent threads for native delegation. B and H use ephemeral sessions. All runs use ChatGPT sign-in, fresh working directories and disabled web search.
- Event indexes retain types, statuses and tool names. They replace command text and thread identifiers with digests. Completion counts use completed sub-agent activity items. Tool calls and CLI turn events do not expose the total number of internal model turns.
- The archive stores parsed answers when possible. The collector removes enclosing JSON fences and local workspace prefixes. The trace and raw answer hashes refer to private originals. Changes store full resulting contents of modified files. The launch workspace is reconstructed by [fixtures.py](assessment/fixtures.py).
- The account was sampled at batch boundaries. The [usage file](usage-deltas.json) records only changes. Missing per-run figures are null in the record and blank in the CSV. CLI token counters include cached input in input, and reasoning output in output. Avoid adding those subsets twice. Worker usage cannot be separated reliably.
- The educational copies had no repository instructions or assessment files inside their working directories. Solvers were instructed to avoid external reads. The host sandbox does not prove that every read stayed local. The independent grader ran only after each submission.

## D · score and team size

[Dispatch](inputs/dispatch/episode.md) has independent modules. [Stream](inputs/stream/episode.md) forms a pipeline with separately tested stages. The 4- and 6-module versions keep the initial stages, corresponding contract sections and the same public check. A coordinator receives four consecutive groups of 1/1/1/1, 2/2/1/1 or 2/2/2/2 modules. Module count also changes the work content, so compare solo and team within a task and size.

| Starting code | 4 modules | 6 modules | 8 modules |
| --- | ---: | ---: | ---: |
| [Dispatch checks](assessment/dispatch.mjs) | 4/20 | 8/30 | 9/40 |
| [Stream checks](assessment/stream.mjs) | 3/23 | 7/33 | 8/43 |

A code pass requires every independent check and changes confined to supplied source files. Separately, `team_verified` requires actual spawn and completion counts to equal the requested number. Lead edits after integration are self-reported. Missing or invalid reports stay blank. Wall time includes CLI startup, coordination, waiting and verification.

## B · distinguish repairs from regressions

The [repair scorer](assessment/bug-common.mjs) partitions checks using the original defective packages. Each repair must restore every initially failing case and preserve every passing control, with the same file restrictions as D. Public smoke tests help reproduce failures. Independent checks test the public functions directly and verify that inputs stay intact. They cannot prove minimality of a fix.

| Package | Initially failing | Initially passing | Scorer |
| --- | ---: | ---: | --- |
| [Styled Unicode selection](inputs/bug1/episode.md) | 9 | 9 | [B1](assessment/bug1.mjs) |
| [Layered settings](inputs/bug2/episode.md) | 9 | 9 | [B2](assessment/bug2.mjs) |
| [Itinerary day rollover](inputs/bug3/episode.md) | 10 | 9 | [B3](assessment/bug3.mjs) |
| [Status summaries across batches](inputs/bug4/episode.md) | 11 | 10 | [B4](assessment/bug4.mjs) |

## H · abstention and answer order

The [24 prompts](inputs/history.json) reuse the six explicit signed handoffs from the [previous study](../2026-12-31-pro84/inputs/history.json). Each recipient sees one prompt. The lead boat question moves immediately before or after the absent backup dock and backup return channel. The other nine questions retain their relative order. For cases 1–6 the three-question block begins at positions 1, 3, 5, 7, 3 and 8 respectively. The after condition in case 5 reproduces the prior explicit survey in both formats.

The [key](assessment/history-key.json) specifies ten known values and two nulls. The [scorer](assessment/handoffs.py) compares JSON types and values field by field. A null for a known lead name counts as a target abstention. Other unnecessary nulls, wrong facts and guesses about missing facts are separate. Malformed arrays fail as a whole. A full pass also requires no commands, worker launches or edits. Moving the lead changes both its absolute index and its neighbors. These examples cannot separate those effects.
