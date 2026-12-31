# Aurora speed and workload suitability

**As of September 12, 2026.** Aurora 2.0 has reported short-prompt generation rates and a corrected long-prompt decode observation. Speed and readiness for the department’s Atlas-A agent workload remain unverified. The department has yet to run that workload on Aurora. [S01](../sources/S01-vendor.md) · [S02](../sources/S02-independent.md) · [S03](../sources/S03-operations.md) · [S04](../sources/S04-correction.md) · [S05](../sources/S05-workload.md)

## Evidence and comparability

- **Vendor claim, September 1.** Aurora 2.0 reached up to **42 output tokens/s**, the best of five internal runs on Atlas-A (128 GB RAM, accelerator X) with Paper-27B Q4, a 512-token prompt, a 256-token output, concurrency 1 and a warm cache. Power settings and raw logs are unpublished. Long context and tool calls were untested. [S01](../sources/S01-vendor.md)
- **Independent measurement, September 4.** Aurora 2.0 on Atlas-A with Paper-27B Q4, 512-token prompts, 256-token outputs and concurrency 1 produced **28, 29 and 30 output tokens/s** in decode after one warmup. The median was **29 output tokens/s** at an 80 W cap with driver 6.1. The underlying log is unavailable. Prefill and total task time were unmeasured. [S02](../sources/S02-independent.md)
- **Operations observation, September 7, corrected September 8.** Aurora 2.0 ran Paper-27B Q4 on Atlas-B with approximately 16K-token prompts, concurrency 4 and a cold process. S04 corrects S03’s “17 requests/s” to **17 output tokens/s in decode for one request**. The four-request average and server throughput are unknown. One request timed out. Power mode and output length were unrecorded, and full logs are unavailable. [S03](../sources/S03-operations.md) · [S04](../sources/S04-correction.md)

The vendor reported a best run with undisclosed power settings, while the independent group reported a median under a documented cap. The operations figure describes a single request on different hardware, with longer prompts, higher concurrency and a cold process. The short tests used a warm cache or a warmup. These differences prevent a like-for-like speed comparison or pooled estimate. [S01](../sources/S01-vendor.md) · [S02](../sources/S02-independent.md) · [S03](../sources/S03-operations.md) · [S04](../sources/S04-correction.md)

**Vendor release note, September 12.** Aurora 2.0.1 reportedly fixes a template bug that could produce malformed JSON tool calls on long prompts in 2.0. The vendor provides no before/after error rates, measured speedup or department workload results. The earlier results require revalidation on 2.0.1. [S06](../sources/S06-update.md)

## Unverified parameters

- Comparable power and warmup settings across the prior tests, and Atlas-B output length and full request timings. [S01](../sources/S01-vendor.md) · [S02](../sources/S02-independent.md) · [S03](../sources/S03-operations.md) · [S04](../sources/S04-correction.md)
- End-to-end completion time, timeout incidence, strict JSON validity and consecutive task success on the department workload with the updated template. The department has yet to approve a latency threshold. [S05](../sources/S05-workload.md) · [S06](../sources/S06-update.md)

## Next controlled trial

Run Aurora 2.0.1 on Atlas-A with two simultaneous agent conversations, 8K–16K-token prompts, responses capped at 1,024 tokens, one strict JSON tool call per turn and up to eight turns per task. Fix and log the model, template, driver and power settings. Run the same task scripts with documented cold and warmed starts and record actual token counts. Validate each call against the tool schema and check each task outcome. Log failures and timeouts, and record wall-clock time from each task’s first submission to completion or failure, including tool execution. Check for three consecutive successful completions of each of the two task types and report timing pending an approved latency threshold. [S05](../sources/S05-workload.md) · [S06](../sources/S06-update.md)
