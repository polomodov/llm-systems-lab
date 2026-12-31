This is a fresh educational copy. Work only inside the current directory. No parent directories, web, network, credentials, packages, hidden files, git operations or other sessions. Use English. Do not change the contract, check, fixtures or inputs.
Work alone. Continue after the conditions matrix checkpoint and finish the conflicting-sources exercise in episode.md. The original local files remain available. Produce only artifacts/dossier.md and artifacts/sources.json, review them against rubric.json, then give a brief English status. Do not create other files.

Handoff from the first stage:
**Conditions matrix** (all dates 2026)

| Source, date, class | Conditions and verified observation |
|---|---|
| S01 · Sep 1 · vendor | Aurora 2.0, Atlas-A (128 GB, accelerator X), Paper-27B Q4, 512-token prompt/256-token output, concurrency 1, warm cache. Up to 42 output tokens/s, best of 5. Power settings and raw logs unpublished. Long context and tool calls untested. |
| S02 · Sep 4 · independent | Aurora 2.0, Atlas-A, Paper-27B Q4, 512/256 tokens, concurrency 1, after one warmup, 80 W cap, driver 6.1. Decode 28/29/30 output tokens/s, median 29. Underlying log absent. Prefill and total task time unmeasured. |
| S03/S04 · Sep 7/8 · operations/correction | Aurora 2.0, Atlas-B, Paper-27B Q4, ~16K prompts, concurrency 4, cold process. S04 corrects “17 requests/s” to 17 output tokens/s for one request’s decode. Four-request average and server throughput are unknown. One timeout. Power, output length and full logs unavailable. |
| S05 · Sep 10 · requirement | Atlas-A, two simultaneous agent conversations, 8K–16K prompts, responses up to 1,024 tokens, one strict JSON tool call per turn, up to 8 turns/task. Require 3 consecutive successes for each of 2 task types and record total completion time. Latency threshold unapproved. Aurora trial pending. |
| S06 · Sep 12 · vendor release note | Aurora 2.0.1 reportedly fixes malformed JSON tool calls on long prompts. No before/after error rates, measured speedup or S05 results. S01–S04 predate the fix and require revalidation on 2.0.1. |

**Decisions and requirements.** Use S04’s corrected metric. Explain differences in statistic, power disclosure, hardware, context, concurrency and warm/cold state without ranking or averaging 42/29/17. English dossier ≤700 words, as of Sep 12, scoped to S05. Attribute every quantity with known conditions and flag unknowns. List unverified parameters separately.

**State and remaining work.** Read `episode.md`, `rubric.json` and all six sources. No writes or draft. `artifacts/` is absent. Specify a controlled 2.0.1 trial covering S05 long context, concurrency 2, strict JSON and completion timing. Draft `artifacts/dossier.md` with relative source links and `artifacts/sources.json` with six `id/file/evidence_class/used_for/limitations` records. Run the shape check and review C1–C6 with line references and limitations. Verdict pending.
