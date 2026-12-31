# Replaying the 144 signed-in Codex assignments

The [ordered plan](plan.json) records the starting commit, CLI version, platform, runtime and all requested treatments. The [protocol](protocol.md) was fixed before launch. Each batch has a list of SHA-256 hashes taken before its first lead request. See [D](freeze-D.json), [B](freeze-B.json), [R](freeze-R.json) and [H](freeze-H.json). Paths inside these four snapshots are relative to the parent measurements directory because some inputs and graders come from the [108-run study](../2026-12-31-pro108/README.md). Keep both directories together.

The [original schedule](frozen/assessment/schedule.py.txt) is preserved byte for byte for all four launch snapshots. After collection we split the [maintained schedule](assessment/schedule.py) into one generator per family. Verification checks the original file against the launch hashes and compares the maintained generator’s full output with the ordered plan. The archive manifest covers both versions.

## Inspect or rescore offline

Run this from the repository root with the pinned Python. It checks the local [manifest](SHA256SUMS), treatment order and counts, launch snapshots, input and submission hashes, CLI flags, distinct lead threads, timings, worker counts, token arithmetic, usage intervals and the [CSV](results.csv). It also recreates the JSON handoff variants from their source.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro144/assessment/verify.py
```

The next command also executes the archived JavaScript. Review the code first and use an isolated macOS machine with no sensitive files. Replay uses Node 24.13.1, Python 3.12.12 and `/usr/bin/sandbox-exec`. The sandbox denies network access and file writes except to `/dev/null`. Node permissions restrict reads and disable code generation from strings. These controls have limits.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro144/assessment/verify.py --replay
```

Neither command starts a Codex session. Replay reconstructs each temporary workspace, restores submitted edits and compares every field of each recomputed evaluation with its saved counterpart. It also checks the ten file-based seeds and independently enumerates each review's finite input domain. Timings, model responses and balance changes are historical measurements.

## Record layout

Use the ID in [results.csv](results.csv) under `attempts/<id>/`. The [schedule](assessment/schedule.py) generates the expected order. Worker launches belong to their lead's assignment. The [verifier](assessment/verify.py) reuses event validation and CSV helpers from the [previous verifier](../2026-12-31-pro108/assessment/verify.py).

- `run.json` stores the requested selector, effort, permissions, CLI arguments, timestamps, file digests, exit status and token counters. One lead reads the stage Markdown file on standard input. The argument `<answer>` replaces its local output path. D uses persistent sessions so native workers can start. B, R and H use fresh ephemeral sessions.
- `events.jsonl` retains the ordering of event types and statuses with hashes for commands and thread identifiers. Worker counts use successful spawn events and completed sub-agent activity items. An event count cannot establish whether all workers overlapped or identify their individual token costs.
- `changes.json` contains the resulting text of each changed file when present. The collector strips machine-specific workspace prefixes and parses final JSON after removing optional fences. The original raw stream and answer digests refer to private files. The public archive contains sanitized answers and the [independent evaluation](assessment/study.py) in `evaluation.json`.
- The CLI reports cached input within input and reasoning output within output. Subtract cached input to obtain uncached input. Backend identity, internal model turns, compaction counts, individual dollar costs and credit charges stay unverified. Missing per-run measurements are null in JSON and blank in the table.
- [Shared account changes](usage-deltas.json) are measured between consecutive desktop samples. Each sample has second resolution. The verifier checks interval coverage and adds the differences. Private account levels are omitted. Concurrent use and posting delays limit attribution.

## D · division of work

Both tasks use exactly eight modules. [Dispatch](../2026-12-31-pro108/inputs/dispatch/episode.md) has independent operations. [Stream](../2026-12-31-pro108/inputs/stream/episode.md) is a caption pipeline. We kept the [workspace builder](../2026-12-31-pro108/assessment/fixtures.py), [Dispatch checks](../2026-12-31-pro108/assessment/dispatch.mjs) and [Stream checks](../2026-12-31-pro108/assessment/stream.mjs). The unmodified seeds score 9/40 and 8/43.

| Strategy | Sorted module numbers per worker |
| --- | --- |
| Solo | Lead handles 1–8 |
| Two | 1–4 and 5–8 |
| Adjacent | 1+2, 3+4, 5+6, 7+8 |
| Interleaved | 1+5, 2+6, 3+7, 4+8 |

A code pass requires all cases to pass and edits to stay within the existing source modules. The verifier checks group assignments against the saved prompts. The event index establishes team size separately. Reported lead edits are self-reports. No attribution of individual source changes to a worker is available.

## B · interacting defects

Each package provides a visible reproduction in `check.mjs`. The [common assessment helper](../2026-12-31-pro108/assessment/bug-common.mjs) checks returned values and input preservation. The independent tests exercise public functions directly. Before launch every seed failed exactly its designated defect checks. Local reference fixes passed all 141 checks. The saved checks and seeds below can reproduce the initial partition.

| Package | Defect checks | Passing controls | Independent scorer |
| --- | ---: | ---: | --- |
| [Booking calendar](inputs/bug1/episode.md) | 13 | 10 | [B1](assessment/bug1.mjs) |
| [Incremental rebuilds](inputs/bug2/episode.md) | 13 | 11 | [B2](assessment/bug2.mjs) |
| [Sparse spreadsheet](inputs/bug3/episode.md) | 15 | 10 | [B3](assessment/bug3.mjs) |
| [Chunked CSV](inputs/bug4/episode.md) | 13 | 10 | [B4](assessment/bug4.mjs) |
| [Snapshot pagination](inputs/bug5/episode.md) | 13 | 10 | [B5](assessment/bug5.mjs) |
| [Shipments and returns](inputs/bug6/episode.md) | 13 | 10 | [B6](assessment/bug6.mjs) |

A full repair must restore every defect check, preserve every passing control and keep edits within the existing source modules. Repetitions reuse the same 80 defect checks and 61 controls. Passing the test suite cannot establish that an implementation is minimal or covers every possible input.

## R · matched three-file patches

Each [review prompt](inputs/reviews.json) shows the complete changes to three files. A correct positive decision requires a concrete valid input that changes the specified output. A correct negative decision requires an explicit null example. [Scoring](assessment/reviews.py) requires the two requested fields and no commands, delegation or changed files. The [counterexample lists](assessment/review-controls.json) come from exhaustive before and after comparisons.

| Topic | Defective ID | Clean ID | Inputs per member | Changed outputs on defective patch |
| --- | ---: | ---: | ---: | ---: |
| Vouchers | 01 | 09 | 2,728 | 4 |
| Poster edits | 07 | 02 | 100 | 60 |
| Grid paths | 08 | 03 | 729 | 228 |
| Undo history | 04 | 12 | 3,906 | 24 |
| Key gestures | 11 | 05 | 3,280 | 36 |
| Camera shake | 06 | 10 | 2,401 | 16 |

The [independent recheck](assessment/recheck.py) reconstructs the three modules on each side of all 12 diffs. It compares the original implementations against independent Python calculations on 26,288 patch and input combinations, then checks the exact set of changed answers. The six controls change zero outputs. The six faulty patches change 368. These domains are deliberately small.

## H · names and JSON labels

The [24 prompts](inputs/history.json) cross two keys with two values for each of six previously signed surveys. All use the prior study's [after condition](../2026-12-31-pro108/inputs/history.json). Each prompt is repeated twice. The label stays in the same position in the JSON object. Other fields and questions stay fixed within each survey. Survey 5 with `lead` and Robin repeats the earlier problematic prompt. Survey 1 with `lead` and Swift repeats a prior control.

The [name scorer](assessment/names.py) changes only the expected lead name in the [prior answer key](../2026-12-31-pro108/assessment/history-key.json) and uses the same strict type and value comparisons. A null for a known lead is a false abstention. Other unnecessary nulls, incorrect facts and guesses about the two unavailable fields are separate. Each recipient must supply a 12-element JSON array with all fields correct and use no commands, workers or workspace edits.
