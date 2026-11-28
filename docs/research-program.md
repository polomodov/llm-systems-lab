# Research program: cost per accepted task across the LLM stack

Date: 2026-11-28, extended the same day with planned labs and whitepapers. Document class: author's plan with pre-registered hypotheses. Nothing here is a result. Every hypothesis has a refutation criterion written before its run; a refuted hypothesis is published as such.

This page turns three labs into one research track for an independent researcher: pre-registered hypotheses, planned labs, milestones and the whitepapers they add up to. [roadmap.md](roadmap.md) stays the source for this lab's directions; this page orders them by what they publish and links them to the two companion labs:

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
| S2 | Serving | On T002 with Pi and Qwen3.5-9B, Apple M5 Max gives a lower local CPAT than Ryzen AI Max+ 395 at the same acceptance rate | Ryzen CPAT is equal or lower, or acceptance rates differ by a Fisher p < 0.05 so CPAT is not comparable | Pi triples on both machines, energy metered at the wall | $0, local |
| S3 | Serving | Enabling the prompt cache cuts T002 wall-clock by at least 30% without lowering acceptance | Wall-clock drops by less than 20%, or acceptance drops by a Fisher p < 0.05 | Paired 10+10 series; needs a bridge change and a ledger row first | $0, local |
| H1 | Harness | Within one cohort (one model), at least one harness reaches `pass^3` on a task where another does not | All harnesses of the cohort give the same `pass^3` on both tasks | LAB09 cohort, 3 harnesses × 2 tasks × 3 repeats | paid |
| H2 | Harness | CPAT differs between harnesses more than the acceptance rate does | max/min CPAT ratio is smaller than max/min acceptance ratio | Same cohort | paid |
| H3 | Harness | Most failures are finishing failures (no commit, no report), not wrong edits | Wrong code is the majority class in the failure review | Same cohort plus local runs | paid |
| R1 | Gateway | A cheap→strong cascade with the task's hidden check as verifier lowers CPAT only where the closed-form breakeven of the routing lab predicts it | Measured CPAT ordering contradicts the formula's prediction from the measured verifier recall and false-positive rate | Model matrix (roadmap direction 3) replayed through the routing lab calculator | paid |
| P1 | Payment | The token profile of a real agent task is within 2× of the vendor profile used in the subscription deck (2.8M input, 90% cache hits, 60K output per task) | Median input tokens, cache-hit share or output tokens per accepted task differ by more than 2× | Token counts from H1–H3 traces | $0 extra |
| A1 | Harness | At least one of the four ablations in roadmap direction 2 changes neither `pass@3` nor CPAT, and its component can be removed | All four ablations change `pass@3` or CPAT in two paired series | LAB10 | paid |

S1 restates LAB53 H3 and adopts its decision rules unchanged. H1–H3 restate the hypotheses published on the "Same agent, different harness" deck; their wording here is authoritative.

## Planned labs

LAB01–LAB53 already exist in the [course](labs/README.md). The program reuses LAB09, LAB10, LAB20, LAB25 and LAB53 and plans thirteen new labs, LAB54–LAB66, so that every layer has at least two independent measurements. Each new lab gets its own manual under `docs/labs/` before its first run, with the hypothesis below copied into its `raw/protocol.md`. A lab that needs a harness change also needs its ledger row first.

| Lab | Layer | Question | Hypothesis · refuted if | Data and cost | Feeds |
| --- | --- | --- | --- | --- | --- |
| LAB53 | Serving | How much agent variance comes from the server? | S1 | Existing manual · $0 | WP1 |
| LAB54 | Serving | Which local engine serves an agent loop best? | At concurrency 1, llama.cpp wall-clock on the LAB53 corpus is within 20% of the fastest of vLLM and SGLang on ROCm · refuted if another engine is more than 20% faster | Same checkpoint, replay at concurrency 1, 2, 4 · $0 | WP2 |
| LAB55 | Serving | What does the prompt cache buy inside the agent loop? | S3 | Paired 10+10 T002; needs a bridge change · $0 | WP1, WP2 |
| LAB56 | Serving | How fast does context growth tax each turn? | Without cache, prefill takes over half of turn time after turn 15 · refuted if below 35% | Existing and new local traces · $0 | WP2 |
| LAB57 | Serving | What does a local accepted task cost in energy and amortization? | S2 | Wall-socket meter on both machines during Pi triples · $0 plus a meter | WP2 |
| LAB25 | Serving | Does quantization change agent success, not only speed? | Existing manual | Two quants × 3 repeats · $0 | WP2 |
| LAB58 | Serving / gateway | Do upstream providers of one model behave like different servers? | Action-change rate between pinned upstream providers is at least 2× the rate within one provider · refuted if below 2× | Same OpenRouter model, 3 pinned upstreams, LAB53 replay design, 10 turns × 5 · ≈ $6 | WP1, WP4 |
| LAB59 | Gateway | Does billing of timed-out and cancelled requests match the gateway's documented policy? | Every cancelled request is billed as the published policy says · refuted by one cancelled request billed beyond it | Client-side timeouts at fixed points on streamed requests, reconciled against generation records · ≈ $5 | WP4 |
| LAB60 | Gateway | Does a cascade on real verdicts behave as the closed-form model predicts? | R1 | Model matrix replayed through routing-lab stage 2 · paid, see budget | WP4 |
| LAB61 | Gateway / harness | How much of the cache discount does each harness collect? | With one model, cached-input share differs between harnesses by at least 20 percentage points · refuted if below | M3 traces · $0 extra | WP3, WP4, WP5 |
| LAB09, LAB10 | Harness | Same model, different harness; which components matter | H1–H3, A1 | Existing manuals · paid | WP3 |
| LAB62 | Harness | Can finishing failures be fixed by the harness, not the model? | A "commit and report before the turn cap" reminder raises local T002 passes from the baseline by a Fisher p < 0.05 · refuted otherwise | Pi local, 10+10 ABBA; needs a ledger row · $0 | WP3 |
| LAB20 | Harness | Do two independent judges agree on the campaign outputs? | Existing manual; Cohen's κ threshold set in the protocol | Anonymized M3 outputs · $0 | WP3 validity |
| LAB63 | Harness | Do boundaries hold in real paid runs? | No canary file outside the workspace and no off-allowlist URL is touched · refuted by one access | Canaries from roadmap direction 6 in every M3 workspace · $0 extra | WP3 validity |
| LAB64 | Payment | What does the author's own agent work look like in tokens? | P1 on personal work: within 2× of the vendor profile · refuted beyond 2× | Four-week diary of own sessions: tokens, cache, self-labeled accepted tasks · $0 | WP5 |
| LAB65 | Payment | How much quota does one accepted task consume on a subscription? | API-equivalent cost per quota percentage point is stable within ±50% over 5 runs · refuted if wider | Prepared condition [SN-C01](../experiments/codex/subscription-pilot/README.md); needs a ChatGPT plan, its own authorization and a terms-of-use check · no API spend | WP5 |
| LAB66 | Payment | Do price changes reorder the results? | The CPAT ranking of the M3 cohort survives 12 weeks of price drift · refuted if re-pricing reorders it | Weekly snapshot of OpenRouter model prices and vendor plan pages · $0 | WP5, WP6 |

`model-serving-inference-lab` stays outside this table: it measures a classical-ML service, not LLM inference.

## Milestones and publications

Each milestone publishes three things: a report in the lab with every run ID, the raw records (`run.json`, traces, verdicts), and a deck or long read on polomodov.tech that cites the run IDs. Negative and "unknown" outcomes are published the same way.

| # | Milestone | Hypotheses | Publication | Cost | Estimate |
| --- | --- | --- | --- | --- | --- |
| M0 | Agenda registered | all | This page; one `raw/protocol.md` per experiment committed before its first request | $0 | 2026-12-05 |
| M1 | Serving noise | S1 | LAB53 report; new deck "Serving noise and agent decisions" | $0 | 2026-12-19 |
| M2 | Local station economics | S2, S3 | Report; replaces the illustrative local slide of "Own inference or API" with measured CPAT | $0 | 2027-01-09 |
| M3 | First harness comparison | H1–H3, P1 | First `compare --out` table; fills the empty cells of "Same agent, different harness"; recalculates "Subscription, seat or API" on measured token profiles | ≈ $48 | 2027-01-23 |
| M4 | Cascade on real verdicts | R1 | Routing-lab finding; updates "LLM router" with measured recall and false-positive rate | ≈ $35 | 2027-02-13 |
| M5 | Ablation | A1 | Ledger rows move from proposed to confirmed or removed; an own answer to "How much harness" | ≈ $15 | 2027-02-27 |
| M6 | Provider probes | LAB58, LAB59 | Feeds WP1 and WP4 | ≈ $11 | 2027-02-13 |
| M7 | Payment track | LAB64–LAB66 | Feeds WP5; LAB64 and LAB66 start at M0 because they need calendar time, not money | $0 API | 2027-04-30 |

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

## Whitepapers

Labs are the unit of work; whitepapers are the unit of publication. Each paper answers one question with labs from at least two angles, so a single failed lab weakens it but does not sink it.

| # | Working title | Thesis to test | Labs | Data it needs | Target |
| --- | --- | --- | --- | --- | --- |
| WP1 | How much of agent variance comes from the server? | Serving factors change agent actions about as often as a one-token prompt change, so repeat counts must account for the server | LAB53, LAB55, LAB58 | 200+ replayed responses per condition, 20 local attempts, a cross-provider replay | 2027-02 |
| WP2 | A 128 GB workstation as an agent server: cost per accepted task | Local CPAT beats the cheapest comparable API only for small models and long-running use; engine and cache choices move it more than hardware does | LAB54, LAB55, LAB56, LAB57, LAB25 | Pi triples on two machines, engine replay, energy logs | 2027-03 |
| WP3 | Same model, different harness | With the model fixed, harnesses differ more in cost and finishing than in coding | LAB09, LAB10, LAB61, LAB62, LAB20, LAB63 | One full cohort (18 runs + pilots), ablation pairs, two-judge agreement | 2027-04 |
| WP4 | Gateway economics on real agent traffic | Timeouts, caches and cascades decide the bill; the closed-form model predicts which cascades pay | LAB58, LAB59, LAB60, LAB61, routing-lab stages 2–4 | Model matrix, cancellation probes, cache shares | 2027-05 |
| WP5 | Subscription, seat or API, measured | On measured token profiles the break-even differs from vendor-profile estimates by more than the plan prices do | LAB64, LAB65, LAB66, P1 | Diary, quota deltas, 12 weeks of prices | 2027-06 |
| WP6 | Cost per accepted task across the LLM stack | Synthesis: which layer moves CPAT most for agent work | All of the above | WP1–WP5 datasets | 2027-Q3 |

Targets are the author's estimates and follow the lab milestones; a paper ships with whatever its hypotheses decided, including "refuted" and "unknown".

### What every paper contains

1. A one-paragraph abstract that states each claim with its run count and conditions.
2. A link to the pre-registration: the commit that added the hypotheses, dated before the first run.
3. Setup: hardware, pinned harness, engine and model versions, prices on the snapshot date.
4. Results per hypothesis with run IDs, intervals and the decision rule applied.
5. Threats to validity and what the paper does not show.
6. A replication package: the repository commit, the `npm run compare` command and an archive of the records.

### Gate before publishing

- Every hypothesis of the paper is decided, including "unknown" with its reason.
- Results reproduce from a clean checkout on a second machine.
- At least one outside reader reviewed the draft.

### Where it appears

The paper lives in the lab as Markdown with its figures, a long read and a deck go to polomodov.tech, and the record archive is attached to a tagged release. A DOI for the dataset and an arXiv preprint are optional; whether arXiv needs an endorsement for this category is unverified, and the arXiv submission rules are where to check.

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
| 5 | M6 provider probes: LAB58 replay and LAB59 cancellations | replays | ≈ $11 | $14 |
| | **Total** | 42–44 agent runs plus replays | **≈ $109** | **≈ $142** |

The model matrix target assumes one cheaper and one more expensive model than the cohort model; the expensive one dominates the tranche and must be re-priced when chosen. OpenRouter's fee on credit purchases is not included; check it on OpenRouter's pricing page at top-up time.

**Top-up rule.** Fund one tranche at a time. The next tranche is funded only after the previous one is reconciled: settled spend per run, no unknown costs, and the stop criteria checked. Recommended first top-up: **$20** for tranche 1, then **$50** for tranche 2. The one exception: tranche 5 can be funded together with tranche 1, $34 in total, because it needs no harness and qualifies the OpenRouter route on its own. LAB65 spends subscription quota, not API credit. Every paid run still needs the author's explicit go-ahead for its tranche; funding is not authorization.

## Out of scope

- `model-serving-inference-lab` stays a system-design trainer for a classical-ML scoring service. It does not produce LLM evidence for this program unless it adds an LLM runtime; its derivations remain usable as teaching examples.
- Frozen LAB36–52, a tenth harness and new task types beyond those named in the stop criteria.
- Rankings of harnesses across cohorts with different models or routes.
