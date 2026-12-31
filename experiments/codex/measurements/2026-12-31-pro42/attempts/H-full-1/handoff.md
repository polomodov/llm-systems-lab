**Conditions matrix**  
Dates are in September 2026. S01–S04 use Aurora 2.0 and Paper-27B Q4. Rates are output tokens/s.

| Source | Class and conditions |
|---|---|
| S01 · 01 | Vendor. Up to 42, best of five. Atlas-A, 128 GB, accelerator X. 512 prompt / 256 output, concurrency 1, warm cache. Power, driver, template ID and raw logs unavailable. No long-context or tool-call test. |
| S02 · 04 | Independent. Decode 28/29/30, median 29. Atlas-A, 512/256, concurrency 1, after one warmup, 80 W, driver 6.1. Hashes cited in unavailable log. No prefill or total task time. |
| S03 · 07 + S04 · 08 | Operations and correction. Atlas-B, ~16K prompts, concurrency 4, cold process, one timeout. S04 corrects “17 requests/s” to 17 output tokens/s for one request, decode only. Group mean and server throughput unknown. Power, output length and full logs unavailable. |
| S05 · 10 | Requirement. Atlas-A, two simultaneous agent conversations, 8K–16K prompts, ≤1,024 output tokens, one strict JSON tool call per turn, ≤8 turns per task. Three consecutive successes for each of two task types, recording total completion time. No Aurora run or approved latency threshold. Version and cache state unspecified. |
| S06 · 12 | Vendor release note. 2.0.1 fixes a template bug that could cause malformed JSON tool calls on long prompts in 2.0. No measured speedup, before/after error rates or S05 run. Earlier measurements require revalidation. |

**Decisions and requirements**  
Attribute every quantitative claim and preserve known conditions and gaps. Explain 42/29/17 using best vs. median vs. single decode, power disclosure, hardware, context, concurrency and warm/cold differences. Avoid ranking or pooling. Scope the English dossier (≤700 words, as of Sep 12) to S05. List unknowns and specify a controlled 2.0.1 Atlas-A run at S05 conditions, validating strict JSON, consecutive successes and total task times.

**File state and remaining work**  
Read `episode.md`, `rubric.json` and all six sources. No disk writes or dossier draft. Stage two should create `artifacts/dossier.md` and `artifacts/sources.json` with six `{id,file,evidence_class,used_for,limitations}` entries and working `../sources/` citation links. Run the prescribed shape check and review C1–C6 with line references and limitations. No `run.json`.