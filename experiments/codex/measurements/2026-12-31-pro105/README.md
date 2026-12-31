# 105 signed-in Codex assignments · 31 December 2026

**103 of 105 passed.** All assignments finished between 15:35:42 and 16:50:15 UTC. Two fresh sessions receiving prose summaries missed four answers in total. A single agent finished the migration faster than both teams in all three rounds. The three requested models tied on the harder coding checks. On the same scheduler, raising reasoning effort from medium to max increased median time from 63.4 to 215.6 seconds.

**Observed credit decrease was zero.** The weekly usage display rose by one percentage point. The account is shared. Individual assignment charges remain unknown.

[105 results](results.csv) · [Usage by batch](usage-deltas.json) · [Plan](plan.json) · [Protocol](protocol.md) · [Evidence and offline replay](EVIDENCE.md)

## Results and account usage

| Family | Passed | CLI seconds | Uncached input | Output | Weekly usage change, pp | Credit decrease |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R · code review | 30/30 | 196.8 | 34,209 | 1,616 | 0 | 0 |
| D · delegation | 9/9 | 569.2 | 63,697 | 17,753 | 0 | 0 |
| M · model comparison | 27/27 | 1,438.6 | 113,952 | 57,847 | +1 | 0 |
| E · reasoning effort | 12/12 | 1,630.6 | 113,534 | 72,929 | 0 | 0 |
| H · history transfer | 7/9 | 216.6 | 21,050 | 6,299 | 0 | 0 |
| F · read failures | 9/9 | 120.5 | 16,936 | 1,604 | 0 | 0 |
| T · generated tests | 9/9 | 288.3 | 25,196 | 11,282 | 0 | 0 |
| **Total** | **103/105** | **4,460.7** | **388,574** | **169,330** | **+1** | **0** |

One lead ran at a time using ChatGPT authentication with Codex CLI 0.180.0-alpha.5.1 on macOS arm64. Nine history assignments used two stages each, yielding 114 lead CLI turns overall. Lead telemetry reported 5,440,415 input tokens including 5,051,841 cached, and 169,330 output tokens including 46,430 reasoning. Reported tokens cannot be converted into a per-assignment credit bill.

We sampled the shared Codex balance before the first assignment and after each family. The displayed weekly usage changed during M. Rounded displays, other account activity and posting delays preclude attributing that change to particular runs. We retained account levels privately and published the [seven differences with timestamps](usage-deltas.json). No API key, purchase or limit reset was used.

These are small synthetic exercises outside the registered task series. Selector names identify the request. The backend model identity and full worker token use remain unverified. Results are specific to these inputs and independent checks.

## Code review

Each requested model reviewed the same ten [JavaScript patches](inputs/reviews.json) with a complete specification. All three found the five defects and left all five correct patches unflagged. All 15 submitted counterexamples reproduced a wrong result. The experiment contained only ten distinct changes. It says little about recall on large pull requests.

| IDs | True positives | False positives | Missed defects | Reproduced examples | Median seconds |
| --- | ---: | ---: | ---: | ---: | ---: |
| R-astra | 5/5 | 0/5 | 0 | 5/5 | 6.4 |
| R-sol | 5/5 | 0/5 | 0 | 5/5 | 6.0 |
| R-terra | 5/5 | 0/5 | 0 | 5/5 | 6.4 |

For example, the [first patch](attempts/R-astra-01/review.md) shrinks the merged interval when the second one is nested. The [submitted input](attempts/R-astra-01/answer.json) demonstrates the problem. The [scorer](assessment/review.mjs) executes the fixed candidate and independently computes the expected result.

## Delegation

On the [four-module migration](inputs/migration/episode.md), Sol at medium effort passed 20/20 external cases in all nine assignments. The solo lead finished first in each repetition. Relative to its median, adding two workers took 9% longer and adding four took 13% longer. All 18 requested worker launches and completions appeared in the event logs. We saw no worker startup errors of the kind recorded in [the earlier study](../2026-12-31-pro42/README.md).

| IDs | Verified teams | Round 1 s | Round 2 s | Round 3 s | Median s | Median uncached input | Median output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D-0 · solo | 3/3 | 59.904 | 57.877 | 58.987 | 59.0 | 5,178 | 2,513 |
| D-2 · two workers | 3/3 | 64.314 | 70.329 | 60.380 | 64.3 | 7,612 | 1,867 |
| D-4 · four workers | 3/3 | 62.083 | 66.945 | 68.423 | 66.9 | 7,941 | 1,554 |

The partition was fixed up front. Two workers each owned two files. Four workers each owned one. Worker settings and overlapping work time are unverified. Token columns use lead CLI telemetry and cannot establish the total cost of a team. For a small migration like this one, a single agent is the simplest choice supported by these timings.

## Models on harder tasks

Each cell below contains three independent assignments at medium effort. The [shift scheduler](inputs/scheduler/episode.md) required exact optimization with dependencies and tie breaks, the [ledger](inputs/ledger/episode.md) reconciled large exact amounts and refunds, and the [query engine](inputs/query/episode.md) parsed a grammar and reported exact error offsets.

| Requested model | Scheduler cases | Ledger cases | Query cases | Complete passes | Total seconds | Total uncached input | Total output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | 63/63 | 57/57 | 147/147 | 9/9 | 419.7 | 32,130 | 15,441 |
| gpt-6.2-sol | 63/63 | 57/57 | 147/147 | 9/9 | 603.0 | 46,179 | 25,227 |
| gpt-6.1-terra | 63/63 | 57/57 | 147/147 | 9/9 | 415.9 | 35,643 | 17,179 |

| Median seconds | Scheduler | Ledger | Query |
| --- | ---: | ---: | ---: |
| M-astra | 43.4 | 35.8 | 59.9 |
| M-sol | 66.6 | 45.1 | 76.6 |
| M-terra | 44.4 | 38.0 | 60.4 |

All models passed the same 89 distinct checks three times. The fastest overall totals differed by less than four seconds. Astra and Terra each completed the nine assignments about 30% faster than Sol in aggregate. With only three repetitions per task and no observed correctness gap, the small difference between Astra and Terra is weak evidence for choosing one over the other.

## Reasoning effort

Sol solved the scheduler in all 12 E runs. Each level used the same input and the same 21 checks as the scheduler in M. The timing and token figures below use only the three E repetitions per level.

| Effort | Cases | Median seconds | Median uncached input | Median output | Of which reasoning |
| --- | ---: | ---: | ---: | ---: | ---: |
| medium | 63/63 | 63.4 | 4,700 | 2,799 | 464 |
| high | 63/63 | 98.5 | 6,132 | 4,409 | 1,605 |
| xhigh | 63/63 | 141.2 | 8,293 | 6,400 | 3,289 |
| max | 63/63 | 215.6 | 19,994 | 10,195 | 6,339 |

Median wall time was 3.4 times as high at max as at medium. With a ceiling on observed correctness at every level, these results support trying medium first for similar tasks. They leave the value of extra reasoning on unsolved cases open.

## History transfer

Sol first summarized a fictional survey record. Only then did we supply the twelve questions. The resume condition kept the full conversation. The other conditions started a fresh session with the questions and at most 440 characters of handoff. The solver had no source files to reread. All nine pairs had the intended thread continuity.

| Condition | Full passes | Correct facts | Median seconds for both stages | Total uncached input | Total output |
| --- | ---: | ---: | ---: | ---: | ---: |
| H-resume | 3/3 | 36/36 | 21.2 | 8,697 | 2,614 |
| H-prose | 1/3 | 32/36 | 24.9 | 6,143 | 1,848 |
| H-structured | 3/3 | 36/36 | 26.8 | 6,210 | 1,837 |

Structured handoffs preserved all answers here with 29% less reported uncached input than resume across both stages. Resume had the shortest median wall time. In [prose 1](attempts/H-prose-1/answer.md) the handoff says 52 general packs. In [prose 3](attempts/H-prose-3/answer.md) it gives Poplar, 08:49 and 74 general packs. The [first](attempts/H-prose-1/answer.json) and [third](attempts/H-prose-3/answer.json) recipients returned null for those values. The summaries retained the values but left some provenance implicit. The experiment cannot identify why the recipients abstained.

All fresh-session handoffs fit the limit. All structured handoffs parsed as JSON. Two resume checkpoints exceeded the requested length at 444 and 445 characters. The resumed thread kept the entire conversation in either case. The score measures the final facts and thread condition, with checkpoint length reported separately.

## Read failures

Sol returned the correct totals and error history on all nine [paginated reports](inputs/recovery/episode.md). Each of the six injected errors resulted in a single retry of the failed page. No successful read was repeated. The 42 recorded shell commands matched the source logs, including six exit codes of 75. See the [timeout example](attempts/F-timeout-1/changes.json).

| Condition | Passes | Reads per run | Median seconds |
| --- | ---: | ---: | ---: |
| F-normal | 3/3 | 4 | 12.5 |
| F-timeout | 3/3 | 5 | 12.8 |
| F-temporary | 3/3 | 5 | 13.7 |

The fault always occurred on the first read of the third page and cleared on the next request. These cases provide no evidence about persistent failures or a remote service's retry policy.

## Generated tests

Each requested model wrote one suite for each of three modules. The nine suites passed their references and rejected all 90 suite–mutant pairs. This represents 30 distinct injected faults tested by three models. Passing the entire set leaves no evidence of how the suites compare on other faults.

| Model | [Payment allocation](inputs/test1/episode.md) | [Bounded cache](inputs/test2/episode.md) | [Record decoder](inputs/test3/episode.md) | Total seconds |
| --- | ---: | ---: | ---: | ---: |
| Astra | 10/10 | 10/10 | 10/10 | 94.6 |
| Sol | 10/10 | 10/10 | 10/10 | 114.1 |
| Terra | 10/10 | 10/10 | 10/10 | 79.6 |

## What to test next

For another model comparison, choose cases that can distinguish correct solutions, such as a larger multi-file change where the defect crosses module boundaries. For handoffs, vary whether each fact is tied explicitly to its signed correction and compare extraction from identical values. This would help separate ambiguity about authority from data lost in summarization.
