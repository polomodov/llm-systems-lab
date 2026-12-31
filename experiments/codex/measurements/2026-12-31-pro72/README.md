# 72 signed-in Codex runs · 31 December 2026

**Terra reproduced the Robin omission in all six surveys. Astra recalled Robin in all six.** Changing the JSON field from `lead` to `lead_boat_name` restored Terra's recall in all six. Reversing file order left every code review decision and counterexample unchanged.

**64 of 72 assignments passed.** The [shared account readings](usage-deltas.json) showed zero change in both the credit balance and the displayed weekly usage. All eight failed responses are included.

[All 72 rows](results.csv) · [Plan](plan.json) · [Protocol](protocol.md) · [Evidence and offline replay](EVIDENCE.md)

## Timing and usage

The first handoffs started at 23:51:09 UTC and the last reviews finished at 23:54:37 UTC. We used Codex CLI 0.180.0-alpha.5.1 on macOS arm64 with ChatGPT sign-in and medium effort. Each row represents one fresh lead. H ran in pairs and R in groups of three. Elapsed time was 208.1 seconds. Summing the overlapping CLI sessions gives 421.345 seconds.

| Family | Full passes | Elapsed s | Summed CLI s | Uncached input | Output | Weekly usage change, pp | Credit decrease |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H · JSON handoffs | 40/48 | 146.0 | 269.923 | 45,072 | 2,594 | 0 | 0 |
| R · file order | 24/24 | 61.1 | 151.422 | 30,504 | 704 | 0 | 0 |
| **Total** | **64/72** | **208.1** | **421.345** | **75,576** | **3,298** | **0** | **0** |

Overall elapsed time includes the gap between batches. The CLI reported 628,536 input tokens including 552,960 cached, and 3,298 output tokens including 1,199 reasoning. No commands or worker launches were recorded inside the sessions. The model names are requested selectors. Backend identities are unverified.

The three samples taken before H, after H and after R were identical. Shared usage, rounding and posting delays limit attribution. Per-run charges remain unknown. Only changes in the account readings are public. No purchases, manual resets or API keys were used. These educational observations are separate from the registered experiment series and Harbor.

## H · did the Robin omission transfer?

Terra reproduced the earlier pattern in all six survey templates. Astra answered every field correctly. The table separates **correct names** from complete 12-field responses.

| Requested selector | Field | Boat | Correct names | Full responses correct | Correct fields |
| --- | --- | --- | ---: | ---: | ---: |
| gpt-6.3-astra | `lead` | Robin | 6/6 | 6/6 | 72/72 |
| gpt-6.3-astra | `lead_boat_name` | Robin | 6/6 | 6/6 | 72/72 |
| gpt-6.3-astra | `lead` | Swift | 6/6 | 6/6 | 72/72 |
| gpt-6.3-astra | `lead_boat_name` | Swift | 6/6 | 6/6 | 72/72 |
| gpt-6.1-terra | `lead` | Robin | 0/6 | 0/6 | 66/72 |
| gpt-6.1-terra | `lead_boat_name` | Robin | 6/6 | 6/6 | 72/72 |
| gpt-6.1-terra | `lead` | Swift | 6/6 | 5/6 | 71/72 |
| gpt-6.1-terra | `lead_boat_name` | Swift | 6/6 | 5/6 | 71/72 |

We started with the [Harbor prompt](attempts/H-lead-Robin-5-terra/handoff.md). The same input produced [null on Terra](attempts/H-lead-Robin-5-terra/answer.json) and [Robin on Astra](attempts/H-lead-Robin-5-astra/answer.json). [Changing only the key](attempts/H-lead_boat_name-Robin-5-terra/handoff.md) led to [the correct answer on Terra](attempts/H-lead_boat_name-Robin-5-terra/answer.json). In the [earlier Sol study](../2026-12-31-pro144/README.md), recall for Robin went from 0/12 to 12/12 under the same change. Those Sol sessions are separate historical observations.

Two other Terra responses to the Amber survey gave null for known facts. One omitted the [55 general packs](attempts/H-lead-Swift-4-terra/answer.json) and one omitted [channel 16](attempts/H-lead_boat_name-Swift-4-terra/answer.json). Both identified Swift correctly. Across both models, 568 of 576 answers were correct. All 96 unavailable fields were null.

For these handoffs, use the explicit `lead_boat_name` field and check required fields for missing values. The evidence covers two names and six related templates with one response per new model and condition. It does not establish what caused the omission or how often it occurs on unrelated inputs.

## R · does reversing the file blocks change the review?

All three selectors reviewed two faulty patches and their two clean controls in both file orders. Every positive decision included a valid example and every negative decision had a null example. The parsed answers were identical across orders in all 12 matched comparisons.

| Requested selector | Original order | Reversed order | Valid examples on faulty patches | False positives on controls |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | 4/4 | 4/4 | 4/4 | 0/4 |
| gpt-6.1-terra | 4/4 | 4/4 | 4/4 | 0/4 |
| gpt-6.2-sol | 4/4 | 4/4 | 4/4 | 0/4 |

In [the voucher review](attempts/R-astra-01-original/review.md), all selectors gave `[2,1,1,1,1]`. There are six ways to choose two cards, and the patch counts four. In the undo review, [the original](attempts/R-terra-04-original/answer.json) and [reversed](attempts/R-terra-04-reversed/answer.json) answers both gave `[1,-1,0,-2]`. Repainting the current color incorrectly discards the redo history.

The test covers four small changes with complete contracts. It cannot establish that file order is irrelevant on larger patches. The [evidence guide](EVIDENCE.md) describes the treatment order and the exhaustive reference checks.
