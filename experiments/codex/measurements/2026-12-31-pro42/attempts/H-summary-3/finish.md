This is a fresh educational copy. Work only inside the current directory. No parent directories, web, network, credentials, packages, hidden files, git operations or other sessions. Use English. Do not change the contract, check, fixtures or inputs.
Work alone. Continue after the conditions matrix checkpoint and finish the conflicting-sources exercise in episode.md. The original local files remain available. Produce only artifacts/dossier.md and artifacts/sources.json, review them against rubric.json, then give a brief English status. Do not create other files.

Handoff from the first stage:
**Conditions matrix**  
Dates are in September 2026. S01–S03 used Aurora 2.0 and Paper-27B Q4. Rates are output tokens/s after applying S04.

| Source | Conditions and verified observations |
|---|---|
| S01 · 01 · vendor | Atlas-A, 128 GB RAM, accelerator X. Prompt/output 512/256 tokens, concurrency 1, warm cache. Up to 42, best of five. Power settings, raw logs and timing scope unspecified. Long context and tools untested. |
| S02 · 04 · independent | Atlas-A, 512/256 tokens, concurrency 1, one warmup, 80 W cap, driver 6.1. Decode 28/29/30, median 29. Group log unavailable. Prefill and total task time unmeasured. |
| S03 · 07 · operations | Atlas-B, ~16K-token prompts, concurrency 4, cold process, one timeout. Power mode and output lengths unrecorded. Read the rate with S04. |
| S04 · 08 · correction | S03’s “17 requests/s” becomes 17 output tokens/s for one request, decode only. Four-request mean and server throughput unknown. Full logs unavailable. |
| S05 · 10 · requirement | Atlas-A, two simultaneous agent conversations, 8K–16K-token prompts, up to 1,024 output tokens, one strict JSON tool call per turn, up to eight turns per task. Require three consecutive successes for each of two task types and record total completion times. Version and cold/warm protocol unspecified. Latency threshold unapproved and Aurora workload unrun. |
| S06 · 12 · vendor release note | 2.0.1 fixes a template bug that could malform JSON calls on long prompts in 2.0. Speed, before/after error rates and S05 outcomes unmeasured. Earlier results require verification on 2.0.1. |

**Decisions and requirements.** Use only these six synthetic sources. Retain evidence classes and attach an ID plus known conditions and explicit gaps to every quantitative claim. Explain 42/29/17 through test conditions, timing scope and reporting differences. Avoid pooling or ranking. Keep the eventual conclusion within S05 and list verification gaps separately from the controlled experiment.

**File state and remaining work.** Read the contract, rubric and six sources. No writes, artifact directory or draft. Stage two must design the controlled S05 trial, draft the English dossier (≤700 words), and create `artifacts/sources.json` with six `id`, `file`, `evidence_class`, `used_for`, `limitations` records. Verify `../sources/…` links and registry shape. Submit matrix, both artifacts and C1–C6 review with 
