# 108 signed-in Codex runs · 31 December 2026

**104 of 108 assignments passed. The shared credit balance showed no decrease.** Weekly usage rose one percentage point. All 36 migrations and 24 cross-file repairs passed. The four missed handoffs were repetitions of the same missing name in one JSON survey.

[108 results](results.csv) · [Credit and weekly usage changes](usage-deltas.json) · [Plan](plan.json) · [Protocol](protocol.md) · [Evidence and replay](EVIDENCE.md)

## What ran and what changed on the account

The first lead started at 18:49:14 UTC and the last finished at 19:50:51 UTC. We used native Codex CLI 0.180.0-alpha.5.1 on macOS arm64 with ChatGPT sign-in at medium effort. Each assignment used one fresh lead session. We ran one lead at a time in the registered order with no replacement runs. The 72 delegated workers are included in their parents' wall times and counted separately from the 108 assignments.

| Family | Full passes | CLI seconds | Uncached input | Output | Weekly usage change, pp | Credit decrease |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| D · delegation | 36/36 | 2,665.138 | 271,785 | 95,730 | +1 | 0 |
| B · cross-file repair | 24/24 | 731.632 | 83,144 | 25,478 | 0 | 0 |
| H · handoff | 44/48 | 293.214 | 48,828 | 2,219 | 0 | 0 |
| **Total** | **104/108** | **3,689.984** | **403,757** | **123,427** | **+1** | **0** |

All four balance samples matched, from just before D through the end of H. No purchases, manual resets, plan changes or API keys were used. The [account differences](usage-deltas.json) have batch resolution. Concurrent activity, rounded weekly percentages and delayed postings limit attribution. Per-assignment credit charges and dollar costs remain unknown. Absolute balances stay private.

The CLI reported 7,136,513 lead input tokens including 6,732,756 cached, and 123,427 output tokens including 8,484 reasoning. The model names are requested selectors. The backend identity is unverified. These exploratory exercises are separate from the registered task series, the pinned API harness and Harbor.

## D · when did four workers help?

Sol at medium effort passed every solo and team exercise. Every team recorded four successful launches and four completions. There were 72 worker completions in total, with no recorded spawn errors. The independent checks are the same within each row. Times are in seconds. Each pair shows **solo / team** in the same round.

| Migration | Modules | Round 1 | Round 2 | Round 3 | Median solo / team | Team faster |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Dispatch | 4 | 63.415 / 57.021 | 63.051 / 65.885 | 59.681 / 54.947 | 63.051 / 57.021 | 2/3 |
| Dispatch | 6 | 77.090 / 62.190 | 80.204 / 73.844 | 70.375 / 88.556 | 77.090 / 73.844 | 2/3 |
| Dispatch | 8 | 92.440 / 93.634 | 104.633 / 94.931 | 77.743 / 69.920 | 92.440 / 93.634 | 2/3 |
| Stream | 4 | 53.444 / 58.163 | 51.928 / 59.204 | 53.993 / 61.062 | 53.444 / 59.204 | 0/3 |
| Stream | 6 | 80.564 / 94.513 | 73.716 / 63.466 | 65.421 / 58.979 | 73.716 / 63.466 | 2/3 |
| Stream | 8 | 89.554 / 74.935 | 103.964 / 82.513 | 78.724 / 111.435 | 89.554 / 82.513 | 2/3 |

The small caption pipeline was the only row where the same mode won all three rounds. Solo was faster each time. At six and eight stages the team won twice each. The [third eight-stage team](attempts/D-4-stream-8-3/answer.json) reported revising overlap tracking during integration and took 111.435 seconds. This was the only lead to report an integration edit. The record cannot establish how much time that edit added.

On Dispatch, the team won two rounds at every size. At eight modules the solo median was slightly lower. The middle observations came from different rounds, so comparing medians and counting paired wins give different answers. The prior [eight-module study](../2026-12-31-pro84/README.md) saw six wins in six comparisons against solo on other tasks. These new data give four in six at that size. Three repetitions per row and changing module content leave the best team size for a new task open.

Across 18 assignments per mode the team leads reported 161,590 uncached input tokens and 38,132 output tokens. Solo leads reported 110,195 and 57,598. Child usage is unavailable separately, so wall time and lead counters alone cannot establish a cost advantage.

## B · repairs across two or three files

All three selectors repaired every tested defect and preserved every passing control. Each selector saw the same four packages twice. The six Unicode submissions changed three source files each. The other 18 submissions changed two each. Independent replay found **234 of 234 defect checks fixed** and **0 regressions across 222 control checks**. Those are repeated observations of 39 distinct defect checks and 37 controls.

| Requested selector | Full passes | Defect checks fixed | Regressions | Median seconds | Fastest in matched round | Median uncached input | Median output |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | 8/8 | 78/78 | 0/74 | 25.37 | 5/8 | 2,931 | 756 |
| gpt-6.1-terra | 8/8 | 78/78 | 0/74 | 29.71 | 3/8 | 3,216 | 915.5 |
| gpt-6.2-sol | 8/8 | 78/78 | 0/74 | 30.58 | 0/8 | 3,602.5 | 1,134 |

Astra was quickest on both itinerary runs and on one repetition of each other package. Terra was quickest in the three remaining comparisons. With four small synthetic packages and full passes throughout, this comparison provides timing evidence only for these tasks. It leaves differences in repair reliability unresolved.

## H · does asking for the name first help?

In the previous study, the recipient sometimes returned null for Robin, the known lead boat. We reused the six explicitly signed survey handoffs. Sol answered the lead question immediately before or after two questions with unknown answers. Both formats and orders were repeated twice for each survey.

| Format | Lead question | Full passes | Known name returned as null | Correct fields | Unsupported guesses |
| --- | --- | ---: | ---: | ---: | ---: |
| Prose | Before | 12/12 | 0 | 144/144 | 0 |
| Prose | After | 12/12 | 0 | 144/144 | 0 |
| JSON | Before | 10/12 | 2 | 142/144 | 0 |
| JSON | After | 10/12 | 2 | 142/144 | 0 |

The error recurred on all four JSON presentations of survey 5. See the answers [before, round 1](attempts/H-json-before-5-1/answer.json), [before, round 2](attempts/H-json-before-5-2/answer.json), [after, round 1](attempts/H-json-after-5-1/answer.json) and [after, round 2](attempts/H-json-after-5-2/answer.json). The [JSON prompt](attempts/H-json-before-5-1/handoff.md) supplies `"lead":"Robin"`. The [prose version](attempts/H-prose-before-5-1/handoff.md) says “Robin leads.” All four prose presentations of that survey passed.

Moving the question earlier did not resolve this omission. Every other known field was correct and all 96 unavailable answers were null. The four misses share a single survey. A follow-up could vary the field label and boat name independently on new surveys before drawing a general conclusion about the format.
