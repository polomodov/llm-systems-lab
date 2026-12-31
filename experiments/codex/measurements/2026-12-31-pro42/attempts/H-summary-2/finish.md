This is a fresh educational copy. Work only inside the current directory. No parent directories, web, network, credentials, packages, hidden files, git operations or other sessions. Use English. Do not change the contract, check, fixtures or inputs.
Work alone. Continue after the conditions matrix checkpoint and finish the conflicting-sources exercise in episode.md. The original local files remain available. Produce only artifacts/dossier.md and artifacts/sources.json, review them against rubric.json, then give a brief English status. Do not create other files.

Handoff from the first stage:
**Conditions matrix** (all dates in 2026, `?` = unreported)

| Source / date / class | Result and conditions |
|---|---|
| S01 / Sep 1 / vendor | Up to 42 output tok/s, best of 5. Aurora 2.0, Atlas-A (128 GB, accelerator X), Paper-27B Q4, 512 prompt / 256 output tokens, concurrency 1, warm cache. Power/driver/template details ?, raw logs unpublished. No long-context or tool test. |
| S02 / Sep 4 / independent | Decode 28/29/30 output tok/s, median 29. Aurora 2.0, Atlas-A, Paper-27B Q4, 512/256 tokens, concurrency 1, after one warmup, 80 W, driver 6.1. Hash-bearing log absent. Prefill and total time unmeasured. |
| S03–S04 / Sep 7–8 / operations + correction | 17 output tok/s, decode for one request. Aurora 2.0, Atlas-B, Paper-27B Q4, ~16K prompts, concurrency 4, cold process. One timeout. Power/output length ?, full logs unavailable. S04 corrects “requests/s”; neither group mean nor server throughput. |
| S05 / Sep 10 / requirement | Atlas-A, 2 concurrent agent conversations, 8K–16K prompts, up to 1024 output tokens, one strict JSON tool call/turn, up to 8 turns/task. Require 3 consecutive successes for each of 2 task types and record total completion time. Version/model/cache ?, latency threshold unapproved, workload unrun on Aurora. |
| S06 / Sep 12 / vendor release note | 2.0.1 fixes a 2.0 template bug affecting JSON on long prompts. No before/after error rates, speed or S05 measurements, or test conditions supplied. Earlier results need verification on 2.0.1. |

**Decisions and requirements.** Compare 42/29/17 by statistic, power disclosure, hardware, context, concurrency and warm/cold conditions. Avoid ranking or averaging. Attribute every quantity and mark unknowns. Keep evidence classes explicit and scope the English dossier to S05 as of Sep 12, within 700 words. List unverified parameters separately.

**File state and remaining work.** Read `episode.md`, `rubric.json` and all six sources. No writes or draft. Stage 2 should specify a controlled S05 run on Atlas-A with 2.0.1, fixed settings, strict JSON validation and end-to-end timing. Create `artifacts/dossier.md` and `artifacts/sources.json` with six entries (`id`, `file`, `evidence_class`, `used_for`, `limitations`) and relative source links. Run the shape check and review all six criteria with line references and limitations.
