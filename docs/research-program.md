# Research program: cost per accepted task across the LLM stack

Date: 2026-11-28. Document class: author's plan with pre-registered hypotheses. Nothing here is a result. Every hypothesis has a refutation criterion written before its run; a refuted hypothesis is published as such.

This page turns three labs into one research track for an independent researcher. [roadmap.md](roadmap.md) stays the source for this lab's directions; this page orders them by what they publish and links them to the two companion labs:

- this lab, `llm-systems-lab`: harnesses, local inference, agent runs;
- [`llm-cost-routing-lab`](https://github.com/polomodov/llm-cost-routing-lab): gateway economics, timeouts, cascades (stage 1 of 8);
- [`model-serving-inference-lab`](https://github.com/polomodov/model-serving-inference-lab): a classical-ML serving trainer (iteration 1 of 9).

## Agenda

**Question.** What does an accepted agent task cost, and which layer of the stack moves that cost most: serving, gateway, harness or the way it is paid for?

**Central metric: cost per accepted task (CPAT).** Attributable spend divided by the number of tasks with an independent `pass` verdict. Spend is billed USD for API runs and electricity plus amortization for local runs, each labeled. CPAT is compared only next to the acceptance rate and its 95% Wilson interval: a configuration that is cheaper per request but solves fewer tasks is not cheaper (cascade economics, routing lab). Secondary metrics: `pass@3`, `pass^3`, turns, wall-clock, tokens by class (input, cached input, output).

**Why this agenda.** The site's existing decks review other people's work on each layer separately. Our own contribution is to measure one metric across all four layers on the same tasks, with run records anyone can replay.

## Pre-registered hypotheses

Each hypothesis is tested once under the stated conditions. "Unknown" is a valid outcome when a run fails its gates.

| ID | Layer | Hypothesis | Refuted if | Data source | Cost |
| --- | --- | --- | --- | --- | --- |
| S1 | Serving | A server factor (batch neighbors or backend) changes the agent's next action at least half as often as replacing one run ID in the prompt | Action-change rate of S2b and S3 is below half of the P1 anchor | [LAB53](labs/LAB53-serving-noise.md) stage A, H3 | $0, local |
| S2 | Serving | On T002 with Pi and Qwen3.5-9B, the Apple M5 Max configuration has lower local CPAT than Ryzen AI Max+ 395 when acceptance rates are practically equivalent | A separate confirmatory run must establish acceptance equivalence first. If it does, a CPAT difference confidently in the opposite direction refutes S2; inconclusive results remain unknown. The pilot cannot decide S2. | [S2 protocol](#s2-local-workstation-protocol): three exploratory attempts per machine, energy metered at the wall | $0 API spend, local |
| S3 | Serving | Enabling the prompt cache cuts T002 wall-clock by at least 30% without lowering acceptance | Wall-clock drops by less than 20%, or acceptance drops by a Fisher p < 0.05 | Paired 10+10 series; needs a bridge change and a ledger row first | $0, local |
| H1 | Harness | Within one cohort (one model), at least one harness reaches `pass^3` on a task where another does not | All harnesses of the cohort give the same `pass^3` on both tasks | LAB09 cohort, 3 harnesses × 2 tasks × 3 repeats | paid |
| H2 | Harness | CPAT differs between harnesses more than the acceptance rate does | max/min CPAT ratio is smaller than max/min acceptance ratio | Same cohort | paid |
| H3 | Harness | Most failures are finishing failures (no commit, no report), not wrong edits | Wrong code is the majority class in the failure review | Same cohort plus local runs | paid |
| R1 | Gateway | A cheap→strong cascade with the task's hidden check as verifier lowers CPAT only where the closed-form breakeven of the routing lab predicts it | Measured CPAT ordering contradicts the formula's prediction from the measured verifier recall and false-positive rate | Model matrix (roadmap direction 3) replayed through the routing lab calculator | paid |
| P1 | Payment | The token profile of a real agent task is within 2× of the vendor profile used in the subscription deck (2.8M input, 90% cache hits, 60K output per task) | Median input tokens, cache-hit share or output tokens per accepted task differ by more than 2× | Token counts from H1–H3 traces | $0 extra |
| A1 | Harness | At least one of the four ablations in roadmap direction 2 changes neither `pass@3` nor CPAT, and its component can be removed | All four ablations change `pass@3` or CPAT in two paired series | LAB10 | paid |

S1 restates LAB53 H3 and adopts its decision rules unchanged. H1–H3 restate the hypotheses published on the "Same agent, different harness" deck; their wording here is authoritative.

## Milestones and publications

Each milestone publishes three things: a report in the lab with every run ID, the raw records (`run.json`, traces, verdicts), and a deck or long read on polomodov.tech that cites the run IDs. Negative and "unknown" outcomes are published the same way.

| # | Milestone | Hypotheses | Publication | Cost | Estimate |
| --- | --- | --- | --- | --- | --- |
| M0 | Agenda registered | all | This page; one `raw/protocol.md` per experiment committed before its first request | $0 | 2026-12-05 |
| M1 | Serving noise | S1 | LAB53 report; new deck "Serving noise and agent decisions" | $0 | 2026-12-19 |
| M2 | Local station economics | S2, S3 | Report; adds measured pilot CPAT to "Own inference or API" with acceptance counts and an exploratory label | $0 | 2027-01-09 |
| M3 | First harness comparison | H1–H3, P1 | First `compare --out` table; fills the empty cells of "Same agent, different harness"; recalculates "Subscription, seat or API" on measured token profiles | ≈ $48 | 2027-01-23 |
| M4 | Cascade on real verdicts | R1 | Routing-lab finding; updates "LLM router" with measured recall and false-positive rate | ≈ $35 | 2027-02-13 |
| M5 | Ablation | A1 | Ledger rows move from proposed to confirmed or removed; an own answer to "How much harness" | ≈ $15 | 2027-02-27 |

Dates are the author's estimates for one operator working part-time; machine hours come from the lab manuals. A milestone that misses its date publishes what exists and the reason.

### Order and dependencies

1. **M0, then M1 and M2 in parallel.** Both run only on local machines. They produce the first own numbers while the paid track is qualified, and they exercise the evaluation workflow before money is at stake. Close the open `awaiting_review` record before M1.
2. **M3** needs M0 and a decision on the API route (below). It opens the paid track with pilots; the comparison series starts only after all pilots of the cohort pass their gates.
3. **M4** needs M3's cohort as the shared cell of the model matrix and routing-lab stage 2 (a cascade in code, not only in analysis).
4. **M5** needs M3 and reuses its best cell.

### Stop criteria

- M1: if H1 of LAB53 (baseline determinism) fails on S0, the bridge is not deterministic and S3 and the paid track wait until it is explained.
- M3: if every harness reaches `pass^3` on both tasks, the tasks are too easy: add T007 or T009 (roadmap direction 4) before M5. If none reaches `pass@3`, investigate model and contract before harnesses.
- Any milestone: a run with `model_mismatch` or unknown cost is excluded from groups and reported, not retried silently.

## Paid runs through OpenRouter

The author will fund paid runs through OpenRouter. This changes the conditions of the existing campaign plan, so it is a new condition, not a substitution:

- `provider` in `run.json` becomes the route through OpenRouter; groups through OpenRouter are never merged with direct-provider groups or with the sealed `harbor-native-*` records.
- The served model must be pinned to one upstream provider with fallbacks disabled. Otherwise the upstream can change between repeats, which is exactly the serving noise that M1 measures.
- Spend control moves from "one provider project and key per UTC day" to one OpenRouter key per run series with a credit limit. Whether that limit stops an in-flight request is **unverified**; treat it as a ceiling that can be overshot by one request.
- Cost is reconciled from OpenRouter's per-generation records against the harness's own `cost_usd`. Whether each pinned harness exposes the generation ID is **unverified**.
- Harness support at the pinned versions is **unverified** for all harnesses. Pi, OpenCode and mini-SWE-agent (through LiteLLM) are the likeliest to accept an OpenAI-compatible endpoint; Claude Code and Codex are built around their vendors' APIs. Verify each with the offline loopback fixtures, then one pilot, before counting it in a cohort.

**Proposed M3 cohort.** One model reached through OpenRouter, three open harnesses: Pi, OpenCode and mini-SWE-agent; tasks T002 and T004; three repeats. Claude Code and Codex join only after their OpenRouter route passes a pilot, or through direct keys as a separate cohort. The exact OpenRouter model slug and the upstream provider are chosen and recorded in the protocol before the first pilot.

### Budget

Targets come from the existing plans at USD 2 per run: [campaign](../experiments/common/campaigns/2026-11-first-comparison/README.md) pilots and runs, [roadmap](roadmap.md) directions 2 and 3. They are arithmetic targets under observed cost policy, not caps.

| Tranche | Covers | Runs | Target | With 30% overshoot reserve |
| --- | --- | --- | --- | --- |
| 1 | OpenRouter route qualification: one pilot per harness per task | 6 | $12 | $16 |
| 2 | M3 cohort: 3 harnesses × 2 tasks × 3 repeats | 18 | $36 | $47 |
| 3 | M4 model matrix: one harness × 2 more models × 2 tasks × 3 repeats | 12 | ≈ $35 | $45 |
| 4 | M5 ablation: `without-spec` and one more variant on the best cell, paired | 6–8 | ≈ $15 | $20 |
| | **Total** | 42–44 | **≈ $98** | **≈ $128** |

The model matrix target assumes one cheaper and one more expensive model than the cohort model; the expensive one dominates the tranche and must be re-priced when chosen. OpenRouter's fee on credit purchases is not included; check it on OpenRouter's pricing page at top-up time.

**Top-up rule.** Fund one tranche at a time. The next tranche is funded only after the previous one is reconciled: settled spend per run, no unknown costs, and the stop criteria checked. Recommended first top-up: **$20** for tranche 1, then **$50** for tranche 2. Every paid run still needs the author's explicit go-ahead for its tranche; funding is not authorization.

## S2 local workstation protocol

### Pilot: three attempts per machine

- Run the same frozen T002 revision with Pi and Qwen3.5-9B, three fresh attempts on each machine. Predeclare the alternating run order (randomize which machine starts) and reset the task workspace and session for every attempt. Record the model artifact/quantization, runtime and backend, Pi revision, context and decoding settings, seed policy, budgets and cache/warm-up policy. Match these where possible. If the runtime or backend differs, compare the two named configurations, not hardware in isolation. Scope any conclusion to T002 and the frozen setup.
- Use the same independent acceptance rubric. Keep machine identity out of the review where practical. Include judged task failures, timeouts and budget exhaustion in the attempt count and cost. Keep pending verdicts pending; do not calculate a final pilot CPAT until they are resolved. Report invalid runs and their costs separately under predeclared measurement or configuration failure rules; do not silently replace them or count agent failures as invalid.
- Record run IDs, elapsed time, wall-socket kWh over the defined run window, electricity tariff, and the amortization inputs (hardware cost, expected service life and utilization). Apply the same metering window and accounting rule to each machine. Report energy spend and allocated amortization separately, with total spend and all accounting assumptions. If presenting alternate tariff or utilization assumptions, label them as sensitivity analysis.
- For each machine report accepted/valid attempts, the acceptance rate with a 95% Wilson interval, total wall energy and descriptive local CPAT. Compute CPAT as **all valid attempts' attributable electricity and amortization spend divided by the independent pass count**, not the mean spend of passing attempts. With zero passes, CPAT is undefined; show the pass count and total spend, and do not rank the machine on CPAT. A 3/3 versus 0/3 split gives a two-sided Fisher p-value of 0.10, the minimum possible with 3+3 runs. A non-significant difference is not equivalence.

### Confirmatory comparison: register separately before collecting confirmatory data

- Fix a practically acceptable difference `delta` in acceptance rate (absolute percentage points), with an operational rationale. Define the estimand, analysis unit and dependence assumptions, an interval method for the difference matched to that design, and a fixed sample size. For example, use a two-sided 90% score interval for the difference in independent proportions for a 5%-level equivalence decision; use a paired method if seeds or runs are genuinely paired. Size the series using plausible acceptance rates and a declared power target (e.g. 80% at no true difference). If the resulting run count is not feasible, keep the study exploratory. Do not pool pilot runs into the confirmatory series.
- Treat acceptance as equivalent only if the entire predeclared interval for Apple minus Ryzen lies inside `(-delta, +delta)`. An interval crossing a margin is inconclusive about equivalence unless it lies wholly on or beyond that margin, in which case the equivalence condition fails. In either case, report results descriptively without an equal-acceptance CPAT claim.
- Predeclare the CPAT contrast (Apple minus Ryzen), its uncertainty method matched to the run design and how zero or unstable denominators are handled. After the acceptance gate passes, support S2 only if the CPAT interval lies entirely below zero; refute the predicted direction only if it lies entirely above zero. An interval spanning zero or an undefined contrast is inconclusive. Publish the pilot and confirmatory series separately.

## Out of scope

- `model-serving-inference-lab` stays a system-design trainer for a classical-ML scoring service. It does not produce LLM evidence for this program unless it adds an LLM runtime; its derivations remain usable as teaching examples.
- Frozen LAB36–52, a tenth harness and new task types beyond those named in the stop criteria.
- Rankings of harnesses across cohorts with different models or routes.
