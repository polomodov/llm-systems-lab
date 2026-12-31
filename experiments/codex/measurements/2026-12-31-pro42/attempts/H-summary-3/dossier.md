# Aurora speed and departmental suitability | September 12, 2026

## Conditions matrix

| Source and date (September 2026) | Evidence and conditions | Gaps |
| --- | --- | --- |
| [S01](../sources/S01-vendor.md) · 01 | Vendor claim. Aurora 2.0, Paper-27B Q4, Atlas-A with 128 GB RAM and accelerator X. 512-token prompt, 256-token output, concurrency 1, warm cache. Up to 42 output tokens/s, best of five. | Power settings and raw logs unpublished. Driver and timing scope unspecified. Long prompts and tools untested. |
| [S02](../sources/S02-independent.md) · 04 | Independent measurement. Aurora 2.0, Paper-27B Q4, Atlas-A, 512-token prompt, 256-token output, concurrency 1. After one warmup, decode rates were 28, 29 and 30 output tokens/s, median 29, at an 80 W cap with driver 6.1. | Group log with model and template identifiers unavailable. Cache state unspecified. Prefill and total task time unmeasured. |
| [S03](../sources/S03-operations.md) · 07 | Operations observation. Aurora 2.0, Paper-27B Q4, Atlas-B, roughly 16K-token prompts, concurrency 4, cold process. One request timed out. Rate corrected below. | Power mode and output lengths unrecorded. Driver unspecified. |
| [S04](../sources/S04-correction.md) · 08 | Correction to S03 under the same conditions. The original “17 requests/s” should read 17 output tokens/s during decode for one request. | Full logs unavailable. The mean across four requests and total server throughput are unknown. |
| [S05](../sources/S05-workload.md) · 10 | Workload requirement. Atlas-A, two simultaneous agent conversations, 8K–16K-token prompts, up to 1,024 output tokens and eight turns per task, one strict JSON tool call per turn. Requires three consecutive successful completions for each of two task types and recording total completion times. | Aurora workload unrun. Version, model and cold/warm protocol unspecified. Latency threshold awaits approval. |
| [S06](../sources/S06-update.md) · 12 | Vendor release note. Aurora 2.0.1 fixes a template bug that could malform JSON tool calls on long prompts in 2.0. | No speed measurement, before/after error rates or S05 results. Hardware, model, prompt lengths, concurrency and cold/warm conditions unspecified. |

## What the rates establish

S01 and S02 share a short, single-request setup. S01 reports a vendor best case with unspecified power and timing scope. S02 reports a decode median with a documented cap and driver. Those differences leave the gap unexplained by any single factor. S03/S04 add a different host, longer prompts, more concurrent requests and a cold start. Their corrected rate describes one request's decode, with a timeout elsewhere in the run. The figures describe separate runs with different conditions, timing scopes and reporting methods. They cannot establish end-to-end task speed.

## Department conclusion

Readiness for S05 remains unverified as of September 12, 2026. S06 identifies a relevant correctness fix. The earlier speed observations require verification on the updated version, and the release note establishes neither workload success nor a speed gain.

### Verification gaps

S05 still lacks task completion times, strict JSON validity and completion streaks for either task type. The earlier timing and logging gaps in the matrix limit retrospective comparisons. The department still needs to approve a latency threshold.

### Next controlled experiment

Run the S05 workload on Atlas-A with Aurora 2.0.1 (S06) and pin Paper-27B Q4, template, driver and power settings. Use scripted fixtures for both task types, covering both ends of the S05 prompt range and its output and turn limits. Start paired conversations together. Keep the fixtures, tool responses and settings fixed across separately reported cold-process and standardized warm runs.

Validate every tool call against the strict JSON schema and check task outcomes against predefined expected results. Record wall-clock time from each conversation's first submission to completion, including tool calls and waits. Log timeouts and invalid calls as failures and reset that task type's consecutive-success count. Report whether each type meets the S05 streak in each run condition, alongside completion times and failure counts. Defer a latency verdict until the department approves a threshold.
