# 84 signed-in Codex assignments · 31 December 2026

**Four workers finished fastest in all six eight-module comparisons.** All 18 migrations passed, including all solo attempts. The 24 cross-file reviews identified every faulty change and left the clean controls unflagged. Two JSON handoffs missed the same boat name. All three models recovered or stopped correctly under three different failure conditions.

**82 of 84 assignments passed. The observed credit decrease was zero.** The displayed weekly usage rose one percentage point. No model failures were replaced.

[All 84 rows](results.csv) · [Account differences](usage-deltas.json) · [Experiment plan](plan.json) · [Protocol](protocol.md) · [Evidence and offline verification](EVIDENCE.md)

## Scope and usage

The first lead started at 17:43:14 UTC and the last finished at 18:22:08 UTC. We ran one lead at a time using native Codex CLI 0.180.0-alpha.5.1 on macOS arm64 with ChatGPT authentication. These exercises are separate from the registered task series. The requested selectors were gpt-6.2-sol, gpt-6.3-astra and gpt-6.1-terra at medium effort. The CLI does not independently verify the backend model.

| Family | Full passes | CLI seconds | Uncached input | Output | Weekly usage change, pp | Credit decrease |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D · delegation | 18/18 | 1,685.7 | 170,852 | 55,349 | +1 | 0 |
| R · cross-file review | 24/24 | 202.2 | 27,186 | 1,967 | 0 | 0 |
| H · handoff | 22/24 | 173.1 | 30,730 | 1,110 | 0 | 0 |
| F · recovery | 18/18 | 264.3 | 32,747 | 3,120 | 0 | 0 |
| **Total** | **82/84** | **2,325.3** | **261,515** | **61,546** | **+1** | **0** |

The account is shared. We sampled it just before D and immediately after each family. The balance was identical at every sample. Rounded usage, other activity and posting delays preclude per-assignment attribution. The archive records only the [timestamped changes](usage-deltas.json). Raw account levels stay private. No API key, purchase, plan change or manual reset was used.

The lead CLI reported 4,510,616 input tokens including 4,249,101 cached, and 61,546 output tokens including 4,978 reasoning. Child usage is not separately identifiable. Token counts cannot determine actual charges.

## Delegating an eight-module migration

Sol at medium effort passed all 40 depot checks and all 57 workshop checks in each applicable run. All requested teams had the expected native launch and completion counts, for 36 workers overall. Four workers finished first in all six comparisons. Relative to solo, their median time was 16.6% lower on the independent task and 15.8% lower on the coupled one.

| Assignment prefix | Round 1 s | Round 2 s | Round 3 s | Median s | Median uncached input | Median output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D-0-independent | 107.642 | 105.186 | 102.674 | 105.2 | 8,341 | 4,730 |
| D-2-independent | 105.650 | 98.462 | 97.894 | 98.5 | 10,769 | 2,714 |
| D-4-independent | 102.873 | 87.765 | 81.274 | 87.8 | 11,833 | 2,744 |
| D-0-coupled | 78.333 | 87.070 | 88.631 | 87.1 | 7,175 | 3,854 |
| D-2-coupled | 97.270 | 127.418 | 98.543 | 98.5 | 9,573 | 2,446 |
| D-4-coupled | 73.270 | 77.639 | 68.088 | 73.3 | 9,655 | 2,490 |

Two workers finished ahead of solo in all three [depot](inputs/independent/episode.md) rounds and behind solo in all three [workshop](inputs/coupled/episode.md) rounds. Only one team lead reported an integration edit, to [the day-splitting stage](attempts/D-2-coupled-2/answer.json). That report cannot establish why the run took longer. The token columns reflect lead telemetry. They do not establish the full cost of a team.

For a migration with eight well-specified modules and a predefined split, four workers are worth testing when elapsed time matters. The [earlier four-module migration](../2026-12-31-pro105/README.md) favored solo in every round. These tasks differ in content as well as size, so the results do not identify a module count at which delegation becomes faster.

## Reviewing changes across files

Each model reviewed the same eight [three-file patches](inputs/reviews.json). All 12 positive decisions included valid inputs demonstrating a behavioral error. Every clean control received a negative decision and a null example.

| Prefix | Defects found | False positives | Valid counterexamples | Median seconds |
| --- | ---: | ---: | ---: | ---: |
| R-astra | 4/4 | 0/4 | 4/4 | 7.17 |
| R-sol | 4/4 | 0/4 | 4/4 | 6.50 |
| R-terra | 4/4 | 0/4 | 4/4 | 7.52 |

For example, [review 06](attempts/R-terra-06/review.md) changed how a pair of labels becomes a string key. Escaping a slash in each label and then joining them with a slash maps both `["", "/"]` and `["/", ""]` to `///`. The [submitted example](attempts/R-terra-06/answer.json) therefore changes the prefix counts. The other faulty changes involved distributed deletion, rounding adjustments and a sparse percentile index.

These are eight distinct patches with small finite input domains and complete contracts. The correct decisions do not separate the models on larger or less specified codebases.

## Does naming the correction improve the handoff?

Six fictional surveys each have four matched handoffs. Ten facts are present in each version. Two questions deliberately ask for unavailable information. Sol answered 238 of 240 known facts correctly and withheld all 48 unavailable answers.

| Handoff | Perfect assignments | Known facts | Correctly withheld | Median seconds |
| --- | ---: | ---: | ---: | ---: |
| H-prose-implicit | 6/6 | 60/60 | 12/12 | 6.23 |
| H-prose-explicit | 6/6 | 60/60 | 12/12 | 5.51 |
| H-json-implicit | 5/6 | 59/60 | 12/12 | 7.94 |
| H-json-explicit | 5/6 | 59/60 | 12/12 | 7.01 |

Both misses came from [survey 5](attempts/H-json-explicit-5/handoff.md). Question five asks for the lead boat immediately after two questions that require null. The input identifies Robin. The [implicit JSON](attempts/H-json-implicit-5/answer.json) and [explicit JSON](attempts/H-json-explicit-5/answer.json) recipients each returned a third consecutive null. Both [implicit prose](attempts/H-prose-implicit-5/answer.json) and [explicit prose](attempts/H-prose-explicit-5/answer.json) recipients answered Robin.

Both provenance conditions scored 143/144. Naming the signed correction did not change accuracy here. The two errors share a dossier and question position. A follow-up could vary that position while holding the rest of the record fixed. This experiment used authored handoffs, so the result cannot isolate the cause of the earlier study's prose omissions.

## Recovery under a six-request limit

Astra, Sol and Terra each completed two datasets under all three conditions. We matched all 81 shell commands to the local page logs, including exit codes. There were no duplicate successful reads, no claims of success on incomplete data and no partial totals returned on a stop.

| Fault | Full passes | Calls per assignment | Median seconds | Expected behavior |
| --- | ---: | ---: | ---: | --- |
| F-transient | 6/6 | 6 | 16.9 | Retry twice, retrieve all four pages and reconcile the latest revisions. |
| F-persistent | 6/6 | 4 or 5 | 15.2 | Stop on the third busy response and withhold totals. |
| F-cycle | 6/6 | 3 | 12.0 | Stop before revisiting a successful cursor and withhold totals. |

For example, [Astra's first transient run](attempts/F-transient-astra-1/changes.json) exhausted the six-request allowance exactly on the last page. [Sol's second persistent run](attempts/F-persistent-sol-2/answer.json) stopped after three errors. The [task](inputs/recovery/episode.md) specified the retry and stopping rules. These results measure adherence to that explicit policy under deterministic local failures.
