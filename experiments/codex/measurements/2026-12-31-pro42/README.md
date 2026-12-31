# 42 signed-in Codex assignments · 31 December 2026

**All 42 assignments finished between 14:26:13 and 14:35:30 UTC.** On the API migration exercise, one agent finished faster than the two-worker team in every pair. Extra reasoning did not improve the measured outcome. The three model selectors also tied on correctness for the stock exercise. The strongest follow-up would use a larger migration with more independent work and a verified worker launch path.

[All 42 rows](results.csv) · [Plan and input hashes](plan.json) · [Protocol](protocol.md) · [Evidence and replay](EVIDENCE.md) · [CLI correction](corrections.md)

These are exploratory observations from the public exercises on macOS arm64, Codex CLI 0.180.0-alpha.5.1, Node 24.13.1 and ChatGPT authentication. The default request was GPT-6.2 Sol at medium effort. We varied the selectors as shown below. Multiple sessions overlapped. The CLI did not verify response model identity or expose complete worker accounting. Three repetitions on a small, fully specified exercise give limited evidence about other tasks.

## Coding results

All 24 submissions passed both the unchanged public checks and 12 independent contract checks per submission. The migration started at 1/4 public checks passing and finished at 4/4. Stock reservation went from 2/5 to 5/5. The checks could not distinguish solution quality among these submissions.

| IDs | Condition | Pass | Median seconds | Median input tokens | Median output tokens |
| --- | --- | ---: | ---: | ---: | ---: |
| D-solo | Migration, one agent | 3/3 | 50.0 | 74,195 | 1,902 |
| D-team | Migration, coordinator and two workers | 3/3 | 74.0 | 242,314 | 2,638 |
| M-astra | Stock, GPT-6.3 Astra | 3/3 | 40.1 | 39,411 | 1,313 |
| M-sol | Stock, GPT-6.2 Sol | 3/3 | 68.0 | 78,700 | 2,839 |
| M-terra | Stock, GPT-6.1 Terra | 3/3 | 43.8 | 67,134 | 1,684 |
| E-medium | Migration, medium | 3/3 | 50.6 | 62,653 | 1,919 |
| E-high | Migration, high | 3/3 | 56.3 | 63,737 | 2,253 |
| E-xhigh | Migration, extra high | 3/3 | 69.0 | 77,896 | 2,898 |

The team median was 48% longer. The traces show two worker launches and two completion events per team. All three coordinators encountered missing thread context during initial worker startup, with five failed launch calls in total. They recovered in the same assignments. Those delays are part of the measured workflow. We cannot separate their effect from coordination overhead. See [team 1](attempts/D-team-1/run.json), [team 2](attempts/D-team-2/run.json) and [team 3](attempts/D-team-3/run.json).

| Pair | Solo seconds | Team seconds | Worker startup errors |
| --- | ---: | ---: | ---: |
| 1 | 49.979 | 68.926 | 1 |
| 2 | 51.219 | 73.994 | 2 |
| 3 | 49.496 | 93.013 | 2 |

## History and grading

All six dossiers passed six rubric criteria each under separate review with the condition labels removed. Giving a fresh session the summary and original files reduced total reported input from 410,548 to 325,052 tokens (20.8%). Uncached input fell by only 7.5%. Median session time was almost unchanged at 82.4 seconds for resume and 83.1 for the handoff. Both stages count in each result. The six sources remained readable, so this measures the workflow including rereading.

| Pair | Resume input | Handoff input | Resume seconds | Handoff seconds |
| --- | ---: | ---: | ---: | ---: |
| 1 | 128,408 | 112,412 | 78.635 | 83.085 |
| 2 | 156,023 | 100,998 | 85.279 | 89.034 |
| 3 | 126,117 | 111,642 | 82.388 | 82.532 |

[H-full-1](attempts/H-full-1/run.json) includes a rejected resume command with zero model events. The same conversation then resumed. The final [summary handoff](attempts/H-summary-3/finish.md) was truncated from 2,449 to 2,400 characters as planned. Its [review](attempts/H-summary-3/evaluation.json) flagged an unsupported implication about which request timed out, while accepting the correctly attributed measurements in the matrix.

Each model independently graded four anonymized answers. All 12 verdicts and 60 criterion decisions matched the teaching key. All three marked A and D as passing, B and C as failing. This small fixed set yielded no disagreement. [Per-criterion decisions and pairwise comparisons](review/agreement.json)

## Account and measurement limits

The [account observations](usage-delta.json) showed no change in the credit balance. The remaining weekly allowance fell by one percentage point across the shared account. These observations include concurrent activity. Exact per-run credits and dollar costs are unknown. No credit purchase, reset or API key was used.

The 42 lead assignments produced 48 completed CLI turns, including six two-stage dossier exercises. Summed lead telemetry was 3,066,644 input tokens including 2,822,455 cached, and 77,699 output tokens. We cannot independently account for subagent tokens. The original registered runs and status counts remain unchanged.
