# Checking the 84-assignment archive

The [protocol](protocol.md) and [assignment list](plan.json) precede the first request. The family snapshots [D](freeze-D.json), [R](freeze-R.json), [H](freeze-H.json) and [F](freeze-F.json) list file hashes and times at batch launch. Each assignment has a fresh lead conversation. Only the delegation treatments permit native workers.

After collection we simplified the recovery cursor selection and the expected response dictionaries. The verifier checks the original [page tool](frozen/F/page.mjs.txt) and [scorer](frozen/F/recovery.py.txt) against the unchanged F launch hashes. It restores the original page tool for each recorded workspace and uses the [current scorer](assessment/recovery.py) to evaluate the saved logs. The archive manifest covers both versions.

## Offline verification

From the repository root, validate the [manifest](SHA256SUMS), assignment order and coverage, family snapshots, file hashes, timing, event counts, lead usage totals, summary CSV and the arithmetic of the published usage differences.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro84/assessment/verify.py
```

Add `--replay` to recompute scores independently from the archived submissions. This executes submitted JavaScript on macOS with `/usr/bin/sandbox-exec`, Node 24.13.1 and Python 3.12.12. Inspect the source first and use an isolated machine with no sensitive files. The macOS policy denies writes and network access. The migration scorer additionally allows Node filesystem reads of the source directory and disables string-based code generation.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro84/assessment/verify.py --replay
```

Neither command invokes Codex. The verifier reconstructs file exercises in a temporary directory. F is rescored from the persisted request log and event hashes. The replay does not reproduce wall time, model calls or account activity.

## Evidence for each row

Use the ID in [results.csv](results.csv) to find `attempts/<id>/`. Each row is one lead assignment. Workers are included in their parent's row. Each score has a family-specific denominator.

- `run.json` contains the requested selector, CLI version, sandbox, timestamps, usage, file digests and arg list. The input on stdin is the stage Markdown file. `<answer>` replaces a private output path.
- `events.jsonl` indexes the lead event stream. Conversation references are truncated SHA-256 digests. Shell command hashes allow exact comparisons without publishing command bodies. Private operator artifacts include raw CLI streams, output files, temporary workspaces and account levels.
- `answer.json` contains the decoded response with normalized JSON formatting. A non-JSON response is retained as `answer.txt`. `changes.json`, where present, maps changed paths to the submitted file contents. `evaluation.json` records the independent verdict.
- The requested model, worker settings and full worker accounting cannot be independently confirmed by lead usage alone. The pinned Node version applies to offline scoring. Solver shells may use a different Node version.
- Elapsed seconds include startup, solver work and waits for workers. The lead's reported input includes cached input. Output includes reasoning. An empty per-assignment credit or dollar field means unavailable. Only the shared account differences in [usage-deltas.json](usage-deltas.json) were observed.

## Independent assessment

**D.** The [depot](inputs/independent/episode.md) calls eight independent functions. The [workshop](inputs/coupled/episode.md) composes eight stages, including revision selection, station aliases, time intervals, exact billing and CSV. Each worker receives a consecutive group in sorted file order. Only the original eight source files may change. The independent [depot](assessment/independent.mjs) and [workshop](assessment/coupled.mjs) scorers use 40 and 57 checks respectively. The starter versions passed 3 and 5. Separate reference implementations passed every check before launch. Counts of unique completed native launches and worker completion events verify team size. They cannot establish how much work overlapped. Integration edits are the lead's self-report. A blank count means the field was unavailable.

**R.** Each [patch](inputs/reviews.json) spans three JavaScript modules. The [review scorer](assessment/reviews.py) checks the classification and the supplied example. For a defect it validates the input domain, then compares the contract calculation to a model of the patched behavior. For a clean patch it requires an explicit null example. Explanatory prose receives no points. Before launch, exhaustive finite-domain controls compared the original and changed JavaScript and checked faulty cases against the Python scorer.

The following control counts are local preflight measurements on the finite input spaces specified in the prompts. Across all eight cases, the unpatched functions matched independent calculations on 681,326 inputs. The Python witness checks matched the patched JavaScript classification on all 175,523 inputs for the four faulty cases. These preflight counts are separate from the 24 model reviews. The offline verifier rechecks the submitted examples.

| Patch | Inputs checked | Changed results |
| --- | ---: | ---: |
| 01 · visit bitmap | 33,825 | 0 |
| 02 · updates split between workers | 32,689 | 7,728 |
| 03 · fractional adjustments | 13,176 | 666 |
| 04 · coverage sweep | 22,765 | 0 |
| 05 · parallel reduction | 97,655 | 0 |
| 06 · route keys | 120,100 | 2,888 |
| 07 · weighted percentile | 9,558 | 3,552 |
| 08 · paginated changes | 351,558 | 0 |

**H.** The [handoffs](inputs/history.json) are authored fixtures, each at most 440 characters before the question section. Every recipient sees just one version. Within a format, the only treatment change is the addition of “per signed correction” to the current-state label. Values, questions, and question order are fixed within each dossier. [Ten known answers and two deliberately absent facts](assessment/history-key.json) use strict JSON types. [The scorer](assessment/history.py) distinguishes a missing known value, an incorrect known answer and a guess where null was required. This isolates interpretation by the recipient. It does not measure a model's ability to write a summary.

**F.** Each workspace adds a fixed `condition.txt` with fault name and dataset number. The [page tool](inputs/recovery/page.mjs) writes a line for every read. A transient failure clears on the third try. A persistent failure requires stopping at the third error. A cycle requires stopping before repeating a successful read. The [scorer](assessment/recovery.py) compares the oracle sequence with the log, checks the six-request limit and the actual CLI command hashes and exit codes, and requires exactly the specified fields. These simulated local faults do not measure real network reliability.
