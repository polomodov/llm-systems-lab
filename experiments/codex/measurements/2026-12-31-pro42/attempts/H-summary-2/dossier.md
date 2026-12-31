# Aurora speed and department readiness as of September 12, 2026

The department has yet to run its target workload on Aurora. The available results describe generation under specific conditions and leave the department’s tool-call reliability and task completion time unverified. [S05](../sources/S05-workload.md) [S06](../sources/S06-update.md)

## Speed evidence

- **Vendor claim, September 1.** Up to **42 output tokens/s**, best of five internal runs on Aurora 2.0 with Atlas-A (128 GB RAM, accelerator X) and Paper-27B Q4. The test used a 512-token prompt, 256 output tokens, concurrency 1 and a warm cache. Power settings and raw logs are unpublished. Driver and template details are unreported. The test did not cover long prompts or tool calls. [S01](../sources/S01-vendor.md)
- **Independent measurement, September 4.** Decode observations of **28, 29 and 30 output tokens/s**, median **29**, on Aurora 2.0 with Atlas-A and Paper-27B Q4. The test used a 512-token prompt, 256 output tokens, concurrency 1 and one warmup, with an 80 W power cap and driver 6.1. The log containing model and template hashes is unavailable here. Prefill and total task time were unmeasured. [S02](../sources/S02-independent.md)
- **Operations observation and correction, September 7–8.** S04 corrects S03’s “17 requests/s” to **17 output tokens/s during decode for one request**, excluding any interpretation as a group average or total server throughput. The requests used Aurora 2.0 with Atlas-B and Paper-27B Q4, prompts of about 16K tokens, concurrency 4 and a cold process. One request timed out. Power mode and output length were unrecorded, driver and template details were unreported, and full logs are unavailable. [S03](../sources/S03-operations.md) [S04](../sources/S04-correction.md)

The vendor maximum and independent median share hardware, model, token counts and concurrency, but differ in statistic, power disclosure and warm-state description. The corrected operations rate describes a single decode, on different hardware with longer prompts, more concurrency and a cold process. The timing scope of the vendor figure is unspecified beyond output token rate. These figures cannot be pooled or used to rank performance. [S01](../sources/S01-vendor.md) [S02](../sources/S02-independent.md) [S03](../sources/S03-operations.md) [S04](../sources/S04-correction.md)

## Department workload

**Requirement, September 10.** Atlas-A must run two simultaneous agent conversations with 8K–16K-token prompts, up to 1,024 output tokens, one strict JSON tool call per turn and up to eight turns per task. Acceptance requires three consecutive successful tasks for each of two types, with total completion time recorded. S05 specifies no engine version, model or cache state, and the latency threshold awaits approval. Readiness for this workload remains unverified. [S05](../sources/S05-workload.md)

**Vendor release note, September 12.** Aurora 2.0.1 reportedly fixes a 2.0 template bug that could produce malformed JSON tool calls on long prompts. The note supplies no test conditions, before/after error rates, speed measurements or results for the department workload. The earlier rates require verification on 2.0.1. [S06](../sources/S06-update.md)

## Unverified parameters

- Benchmark settings and logs listed above, including whether the warm cache and the post-warmup run represent equivalent states. [S01](../sources/S01-vendor.md) [S02](../sources/S02-independent.md) [S03](../sources/S03-operations.md) [S04](../sources/S04-correction.md)
- On the updated engine, task success, strict JSON validity and end-to-end timing under concurrent department load. The latency threshold remains unapproved. [S05](../sources/S05-workload.md) [S06](../sources/S06-update.md)

## Next controlled run

Run the S05 workload on Atlas-A with Aurora 2.0.1 and the fixed template. Pin the model and quantization, template revision, driver, power mode, sampling settings and tool schemas. Fix the cache policy within each trial block and record cold and warmed blocks separately. Use fixed tasks spanning the required prompt range and exercise the output and turn limits with both conversations active. Validate exactly one JSON tool call per turn against strict syntax and the tool schema, and check task outcomes. Count timeouts, invalid calls and incorrect outcomes as failures that reset the relevant streak. Record wall-clock time from task submission to completion, including prefill, decoding and tool execution. Report the required streaks and observed times. Judge latency once a threshold is approved. [S05](../sources/S05-workload.md) [S06](../sources/S06-update.md)
