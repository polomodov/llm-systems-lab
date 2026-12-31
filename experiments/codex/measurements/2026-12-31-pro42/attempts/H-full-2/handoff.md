**Conditions matrix (September 2026)**

| Source / class | Conditions and observation |
|---|---|
| S01 Sep 1 · vendor | Aurora 2.0, Atlas-A (128 GB, accelerator X), Paper-27B Q4, 512 prompt / 256 output, concurrency 1, warm cache. Up to 42 output tokens/s, best of five. Power and raw logs unpublished. Long context and tools untested. |
| S02 Sep 4 · independent | 2.0, Atlas-A, Paper-27B Q4, 512/256, concurrency 1, after one warmup, 80 W, driver 6.1. Decode 28/29/30 output tokens/s, median 29. Identity log absent. Prefill and total time unmeasured. |
| S03 Sep 7 + S04 Sep 8 · operations + correction | 2.0, Atlas-B, Paper-27B Q4, ~16K prompts, concurrency 4, cold process. S04 corrects “17 requests/s” to 17 output tokens/s for one request’s decode. One timeout. Power and output length unrecorded, full logs unavailable, aggregate throughput unknown. |
| S05 Sep 10 · requirement | Atlas-A, two concurrent agent conversations, 8K–16K prompts, ≤1024 output, one strict JSON tool call/turn, ≤8 turns/task. Three consecutive successes per task type, two types, record total completion time. Workload unrun, latency threshold unapproved. Version, model and warm state unspecified. |
| S06 Sep 12 · vendor release note | 2.0.1 reportedly fixes a long-prompt template bug causing malformed JSON tool calls in 2.0. No before/after error rates, speed measurements or S05 runs supplied. |

**Decisions and requirements.** Keep the three rates separate. S01/S02 share a short setup but use different summaries, and only S02 specifies power. S03/S04 differ in machine, context, concurrency and startup state. Verify transfer to 2.0.1. Use only the six sources in an English dossier ≤700 words as of Sep 12. Cite every quantity with known conditions and identify unknowns. Scope the conclusion to S05 and list unverified parameters separately.

**File state and remaining work.** Read the contract, rubric and all six sources. No writes or visible `artifacts/`. Draft `artifacts/dossier.md` with relative source links and `artifacts/sources.json` with six `{id,file,evidence_class,used_for,limitations}` records. Specify a controlled S05 test on 2.0.1 covering long context, concurrency 2, tool validity and total time. Check JSON and links, then review C1–C6 with line references and limitations. Omit `run.json`.