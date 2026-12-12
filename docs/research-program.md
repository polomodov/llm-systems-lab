# Research program: cost per accepted task across the LLM stack

Date: 2026-11-28, extended the same day with planned labs, whitepapers, a workshop-grade study and an arXiv plan. Document class: author's plan with pre-registered hypotheses. Nothing here is a result. Every hypothesis has a refutation criterion written before its run; a refuted hypothesis is published as such.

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
| S2 | Serving | On T002 with Pi and Qwen3.5-9B, the Apple M5 Max configuration has lower local CPAT than Ryzen AI Max+ 395 when acceptance rates are practically equivalent | A separate confirmatory run must establish acceptance equivalence first. If it does, a CPAT difference confidently in the opposite direction refutes S2; inconclusive results remain unknown. The pilot cannot decide S2. | [S2 protocol](#s2-local-workstation-protocol): three exploratory attempts per machine, energy metered at the wall | $0 API spend, local |
| S3 | Serving | Enabling the prompt cache cuts T002 wall-clock by at least 30% without lowering acceptance | Wall-clock drops by less than 20%, or acceptance drops by a Fisher p < 0.05 | Paired 10+10 series; needs a bridge change and a ledger row first | $0, local |
| H1 | Harness | Within one cohort (one model), at least one harness reaches `pass^3` on a task where another does not | All harnesses of the cohort give the same `pass^3` on both tasks | [Workshop-grade study](#workshop-grade-study): 3 harnesses × 2 models × 40 tasks × 5 repeats | paid |
| H2 | Harness | CPAT differs between harnesses more than the acceptance rate does | max/min CPAT ratio is smaller than max/min acceptance ratio | Same cohort | paid |
| H3 | Harness | Most failures are finishing failures (no commit, no report), not wrong edits | Wrong code is the majority class in the failure review | Same cohort plus local runs | paid |
| R1 | Gateway | A cheap→strong cascade with the task's hidden check as verifier lowers CPAT only where the closed-form breakeven of the routing lab predicts it | Measured CPAT ordering contradicts the formula's prediction from the measured verifier recall and false-positive rate | The two models of the workshop study replayed through the routing lab calculator | $0 extra |
| P1 | Payment | The token profile of a real agent task is within 2× of the vendor profile used in the subscription deck (2.8M input, 90% cache hits, 60K output per task) | Median input tokens, cache-hit share or output tokens per accepted task differ by more than 2× | Token counts from H1–H3 traces | $0 extra |
| A1 | Harness | At least one of the four ablations in roadmap direction 2 changes neither `pass@3` nor CPAT, and its component can be removed | All four ablations change `pass@3` or CPAT in two paired series | LAB10 | paid |

S1 restates LAB53 H3 and adopts its decision rules unchanged. H1–H3 restate the hypotheses published on the "Same agent, different harness" deck; their wording here is authoritative.

## Planned labs

LAB01–LAB53 already exist in the [course](labs/README.md). The program reuses LAB09, LAB10, LAB20, LAB25 and LAB53 and plans fifteen new labs, LAB54–LAB68, so that every layer has at least two independent measurements. Each new lab gets its own manual under `docs/labs/` before its first run, with the hypothesis below copied into its `raw/protocol.md`. A lab that needs a harness change also needs its ledger row first.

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
| LAB64 | Payment | What does the author's own agent work look like in tokens? | P1 on personal work: within 2× of the vendor profile · refuted beyond 2×; plus D2–D4 of [the personal tools study](personal-tools-study.md#design-a-five-tool-diary-extends-lab64) | Eight-week diary of own sessions in five products (Claude Code, Codex, Cursor, Antigravity, OpenCode): tokens, cache, accepted tasks from git · $0 | WP5, WP7 |
| LAB65 | Payment | How much quota does one accepted task consume on a subscription? | API-equivalent cost per quota percentage point is stable within ±50% over 5 runs · refuted if wider | Prepared condition [SN-C01](../experiments/codex/subscription-pilot/README.md); needs a ChatGPT plan, its own authorization and a terms-of-use check · no API spend | WP5 |
| LAB67 | Payment / harness | Do subscription products differ in human time and tokens per accepted task on the author's own backlog? | B1–B4 of [the personal tools study](personal-tools-study.md#design-b-randomized-n-of-1-trial-on-the-authors-backlog-lab67): e.g. human minutes per accepted task differ by at least 1.5× · refuted if the 95% CI lies inside [0.67, 1.5] | Randomized N-of-1: 40 own tasks, Claude Code vs Codex on their plans · $0 API, ≈ 40 author hours | WP7 |
| LAB68 | Payment | Is the quota-to-dollar rate stable across plans and tasks? | C1–C2 of [the personal tools study](personal-tools-study.md#design-c-quota-calibration-extends-lab65-into-lab68) · refuted if spread exceeds ±50% | LAB65 extended to OpenCode Go; 30 sequential runs on WP3 tasks · no API spend | WP5 |
| LAB66 | Payment | Do price changes reorder the results? | The CPAT ranking of the M3 cohort survives 12 weeks of price drift · refuted if re-pricing reorders it | Weekly snapshot of OpenRouter model prices and vendor plan pages · $0 | WP5, WP6 |

`model-serving-inference-lab` stays outside this table: it measures a classical-ML service, not LLM inference.

## Milestones and publications

Each milestone publishes three things: a report in the lab with every run ID, the raw records (`run.json`, traces, verdicts), and a deck or long read on polomodov.tech that cites the run IDs. Negative and "unknown" outcomes are published the same way.

| # | Milestone | Hypotheses | Publication | Cost | Estimate |
| --- | --- | --- | --- | --- | --- |
| M0 | Agenda registered | all | This page; one `raw/protocol.md` per experiment committed before its first request | $0 | 2026-12-05 |
| M1 | Serving noise | S1 | LAB53 report; new deck "Serving noise and agent decisions" | $0 | 2027-01-16 (was 2026-12-19; see the re-plan) |
| M2 | Local station economics | S2, S3 | Report; adds measured pilot CPAT to "Own inference or API" with acceptance counts and an exploratory label | $0 | 2027-01-09 |
| M3 | First harness comparison | H1–H3, P1 | First `compare --out` table; fills the empty cells of "Same agent, different harness"; recalculates "Subscription, seat or API" on measured token profiles | ≈ $1,155 (W0–W3, OpenAI credits) | runs by 2026-12-31; report 2027-02 |
| M4 | Cascade on real verdicts | R1 | Routing-lab finding; updates "LLM router" with measured recall and false-positive rate | $0 extra | 2027-05-31 |
| M5 | Ablation | A1 | Ledger rows move from proposed to confirmed or removed; an own answer to "How much harness" | ≈ $180 (W4, OpenAI credits) | runs by 2026-12-31; report 2027-02 |
| M6 | Provider probes | LAB58, LAB59 | Feeds WP1 and WP4 | ≈ $50 (W6, OpenRouter) | 2027-01-31 |
| M7 | Payment track | LAB64–LAB66, LAB68 | Feeds WP5; LAB64 and LAB66 start at M0 because they need calendar time, not money | $0 API | 2027-04-30 |
| M8 | Personal N-of-1 trial | LAB67 | Feeds WP7; task list committed by 2026-12-31, tasks 2027-01-04 → 02-28 | $0 API, ≈ 40 author hours | 2027-03-31 |

Dates are the author's estimates for one operator working part-time; machine hours come from the lab manuals. A milestone that misses its date publishes what exists and the reason.

### Order and dependencies

1. **M0, then M1 and M2 in parallel.** Both run only on local machines. They produce the first own numbers while the paid track is qualified, and they exercise the evaluation workflow before money is at stake. Close the open `awaiting_review` record before M1.
2. **M3** needs M0 and a decision on the API route (below). It opens the paid track with pilots; the comparison series starts only after all pilots of the cohort pass their gates.
3. **M4** needs M3's two models and routing-lab stage 2 (a cascade in code, not only in analysis).
4. **M5** needs M3 and reuses its best cell.

### Stop criteria

- M1: if H1 of LAB53 (baseline determinism) fails on S0, the bridge is not deterministic and S3 and the paid track wait until it is explained.
- M3: the pilot decision rules in [Analysis and power](#analysis-and-power) apply: grow the task subset if σ_d exceeds 0.30, redraw it if every harness passes under 10% or over 90%.
- Any milestone: a run with `model_mismatch` or unknown cost is excluded from groups and reported, not retried silently.

## Whitepapers

Labs are the unit of work; whitepapers are the unit of publication. Each paper answers one question with labs from at least two angles, so a single failed lab weakens it but does not sink it.

| # | Working title | Thesis to test | Labs | Data it needs | Target |
| --- | --- | --- | --- | --- | --- |
| WP1 | How much of agent variance comes from the server? | Serving factors change agent actions about as often as a one-token prompt change, so repeat counts must account for the server | LAB53, LAB55, LAB58 | 200+ replayed responses per condition, 20 local attempts, a cross-provider replay | 2027-02 |
| WP2 | A 128 GB workstation as an agent server: cost per accepted task | Local CPAT beats the cheapest comparable API only for small models and long-running use; engine and cache choices move it more than hardware does | LAB54, LAB55, LAB56, LAB57, LAB25 | Pi triples on two machines, engine replay, energy logs | 2027-03 |
| WP3 | Same model, different harness | With the model fixed, harnesses differ more in cost and finishing than in coding | LAB09, LAB10, LAB61, LAB62, LAB20, LAB63 | The workshop study: 1,200 main runs, 120 ablation runs, two-judge agreement on a sample | 2027-05 |
| WP4 | Gateway economics on real agent traffic | Timeouts, caches and cascades decide the bill; the closed-form model predicts which cascades pay | LAB58, LAB59, LAB60, LAB61, routing-lab stages 2–4 | Model matrix, cancellation probes, cache shares | 2027-05 |
| WP5 | Subscription, seat or API, measured | On measured token profiles the break-even differs from vendor-profile estimates by more than the plan prices do | LAB64, LAB65, LAB66, P1 | Diary, quota deltas, 12 weeks of prices | 2027-06 |
| WP7 | One engineer, five products | On the author's own backlog, products sold at the same tier differ more in human time and tokens per accepted task than in acceptance, and perceived speed-up does not track measured time | LAB64, LAB67 | 40–60 randomized own tasks, eight-week diary | 2027-05 |
| WP6 | Cost per accepted task across the LLM stack | Synthesis: which layer moves CPAT most for agent work | All of the above | WP1–WP5 and WP7 datasets | 2027-Q3 |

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

**Cohort.** The workshop study below runs its main cohort (Codex, mini-SWE-agent, Pi) on the OpenAI API with the author's credits. OpenRouter carries only the optional open-weight arm and the provider probes, so the harness-support caveats above apply to those harnesses on that route. Claude Code and Codex join only after their OpenRouter route passes a pilot, or through direct keys as a separate cohort. The exact OpenRouter model slug and the upstream provider are chosen and recorded in the protocol before the first pilot.

### Budget

The budget lives in [Workshop budget](#workshop-budget). The earlier tranches on T002 and T004 shrink to the W0 qualification. The OpenRouter notes below apply to the open-weight arm and the provider probes.

## Workshop-grade study

The author's target is papers at the level of a NeurIPS, ICLR or ICML workshop, posted to arXiv. Two lab tasks and three repeats cannot carry that, so the harness comparison (WP3) and the provider-variance part of WP1 move to a public benchmark, more models and more repeats. T002 and T004 remain the lab's qualification and local tasks.

### Design of the WP3 study

| Factor | Choice | Why |
| --- | --- | --- |
| Tasks | A 40-task subset of Terminal-Bench 2.0, stratified by its difficulty labels and fixed by a seeded draw recorded before the first run | Public, containerized, run through Harbor, which this lab already pins; 89 tasks in total; frontier agents score below 65%, so no ceiling ([paper](https://arxiv.org/abs/2601.11868)) |
| Harnesses | Codex, mini-SWE-agent and Pi on the OpenAI API directly: the OpenAI cohort already prepared and fixture-qualified in [`harbor-native-2026-11`](../experiments/common/harbor-native-2026-11/README.md) | Same model, different harness; the route is paid by the author's OpenAI credits |
| Models | Two OpenAI models: `gpt-6.1-sol` (already selected for the cohort) and one cheaper model of the same provider, `gpt-6.1-terra` (chosen 2026-12-12). Optional third arm: one open-weight model through OpenRouter, pinned to one upstream | Tests whether harness effects survive a model change without changing the provider; the open-weight arm adds a provider change |
| Repeats | 5 per task × harness × model | `pass^k` and within-task variance; more tasks beat more repeats for power |
| Main runs | 3 × 2 × 40 × 5 = 1,200 | |
| Ablation | Best harness, mid model, one variant, 40 × 3 = 120 | A1 on a public benchmark |

Whether Harbor 0.25.0 runs the Terminal-Bench 2.0 registry unchanged with each pinned harness adapter is **unverified**; the qualification tranche checks it on five tasks before anything else is paid for.

### Analysis and power

- **Primary outcome:** per-task pass rate. Harness effects are estimated with a mixed-effects logistic model (task as a random intercept, harness and model as fixed effects) and checked with a task-level paired bootstrap. Three pairwise harness comparisons per model use Holm correction.
- **CPAT:** ratio of harnesses with a 95% interval from a bootstrap that resamples tasks, reported only next to the pass-rate difference.
- **Minimum detectable difference** in pass rate, paired over tasks, 80% power. σ_d is the standard deviation of the per-task difference between two harnesses. It is unknown until the pilot, so two values are shown:

| σ_d | Tasks | α = 0.05 | α = 0.05 / 3 (Holm, worst case) |
| --- | --- | --- | --- |
| 0.25 | 40 | 11 pp | 13 pp |
| 0.25 | 60 | 9 pp | 10 pp |
| 0.35 | 40 | 16 pp | 18 pp |
| 0.35 | 89 | 10 pp | 12 pp |

**Decision after the pilot.** If the pilot's σ_d exceeds 0.30, grow the subset toward all 89 tasks rather than adding repeats. If every harness passes under 10% or over 90% of the subset, redraw the subset within the difficulty band that discriminates. Both rules are fixed here, before the pilot.

**Threats recorded in advance:** benchmark contamination for models trained after its release, Harbor adapter differences that are not the harness itself, upstream provider drift (measured by LAB58), and judge-free verification limited to the benchmark's own tests.

### Workshop budget

Per-run cost on Terminal-Bench 2.0 is not published and is **unknown** for our harnesses; the targets below assume $1.50 per run for `gpt-6.1-sol`, $0.375 for the cheaper OpenAI model (`gpt-6.1-terra`, chosen 2026-12-12; a quarter of Sol's list price) and $0.30 for the open-weight model. The pilot replaces these numbers before the main tranches are funded. Sol requests above 272K input tokens are billed at higher rates (campaign plan), so long trajectories can raise the first number.

**Funding.** The author has **$2,000 of OpenAI API credits** for experiments, valid until the end of December 2026, and tops up OpenRouter as needed. Any model restrictions on the credits are to be recorded here before W0. Because of the expiry, W0–W4 run in December; see [December schedule](#december-schedule-for-the-openai-runs).

| Tranche | Covers | Route | Runs | Target |
| --- | --- | --- | --- | --- |
| W0 | Qualification: 3 harnesses × 2 OpenAI models × 5 tasks | OpenAI credits | 30 | $30 |
| W1 | Variance pilot: 3 harnesses × Sol × 40 tasks × 1 | OpenAI credits | 120 | $180 |
| W2 | Main, Sol: the remaining 4 repeats | OpenAI credits | 480 | $720 |
| W3 | Main, cheaper OpenAI model (`gpt-6.1-terra`): 3 × 40 × 5 | OpenAI credits | 600 | $225 |
| W4 | Ablation: best harness, Sol, one variant, 40 × 3 | OpenAI credits | 120 | $180 |
| W5 | Open-weight arm: 3 × 40 × 5 (optional) | OpenRouter | 600 | $180 |
| W6 | Provider probes (LAB58, LAB59) | OpenRouter | replays | $50 |
| | **OpenAI credits** | | 1,350 | **≈ $1,335** |
| | **OpenRouter** | | 600 plus replays | **≈ $230** |

With a 20% reserve, the OpenAI share is about **$1,600** of the $2,000, and OpenRouter about **$280**. The remaining ≈ $400 of credits is held for the pilot's decision rule: if σ_d exceeds 0.30, it pays to grow the Sol subset from 40 toward 52 tasks before anything else. If the rule does not fire, it can fund LAB60 (the cascade between the two OpenAI models) or a second ablation.

**Rules.** One tranche at a time; the next one starts only after the previous one is reconciled, and every tranche needs the author's explicit go-ahead. Runs paid by OpenAI credits and runs through OpenRouter are separate route conditions and are never pooled. The HN-O01 gates in [harbor.md](harbor.md) apply to the OpenAI route: a dedicated project and key per series, a billing export and a spending permit for the exact run.

**First OpenRouter top-up:** about $60 for W6 and early provider probes. W5 is funded only if W1 shows the OpenAI arms are informative.

## arXiv and venues

| Paper | arXiv primary | Cross-list | First venue to target |
| --- | --- | --- | --- |
| WP1 Serving noise | cs.LG | cs.DC | ICLR 2027 workshops (evaluation, reproducibility) |
| WP3 Same model, different harness | cs.SE | cs.AI, cs.LG | ICML 2027 workshops on agents, or LLM4Code-style SE workshops |
| WP2 Workstation CPAT | cs.DC | cs.PF | Systems-for-ML workshops (MLSys, NeurIPS) |
| WP4 Gateway economics | cs.DC | cs.SE | NeurIPS 2027 workshops |
| WP5 Subscription, measured | cs.CY | cs.SE | Technical report on arXiv first |
| WP7 One engineer, five products | cs.SE | cs.HC | ICML 2027 workshops on human-AI interaction or AI for software engineering |
| WP6 Synthesis | cs.SE | cs.LG | After at least two papers are accepted somewhere |

Workshop names and deadlines change every year and are **not verified** here. Typical windows: ICLR workshops around February, ICML workshops around May, NeurIPS workshops around August to September. Fix each target from its call for papers at M0.

**Endorsement.** Since arXiv's [2026-01-21 policy](https://blog.arxiv.org/2026/01/21/attention-authors-updated-endorsement-policy/), a first-time submitter needs either an institutional email together with earlier authorship in the same endorsement domain, or a personal endorsement from an established arXiv author in that domain; arXiv staff cannot endorse. Action at M0: ask a colleague who already publishes in cs, ideally a co-author or reader of WP1, for an endorsement in the domain of the first submission. Check the endorsement page for which categories it covers at submission time.

**Survey-style papers.** arXiv's computer science section has restricted review and position papers that have not passed peer review; whether that applies to WP6 is to be checked against arXiv's moderation rules at the time. WP1–WP5 and WP7 are empirical papers with new data.

**Format and order.** Each paper is LaTeX in `papers/WPn/` with the target venue's style file, a bibliography, and figures generated by scripts from the run records, so `make` rebuilds every number. The default order is: arXiv v1 when the workshop submission goes in, the workshop review, then arXiv v2 with the camera-ready changes. Before posting, check each call for papers: most ML workshops are non-archival and allow preprints, but anonymity rules for double-blind review differ.

### Calendar for the first two papers

The OpenAI credits expire at the end of December 2026, so every OpenAI-funded run (W0–W4) happens in December and analysis and writing follow. WP1 stays local and does not compete for the API.

| Date | WP1 (local, near $0) | WP3 (paid) |
| --- | --- | --- |
| 2026-11-30 – 12-06 | Protocol for LAB53 | Engineering week and W0, see below; endorsement request |
| 2026-12-07 – 12-13 | LAB53 stage A | W1 pilot; power decision by 12-13 |
| 2026-12-14 – 12-20 | LAB53 stage B | W2 main series, Sol |
| 2026-12-21 – 12-27 | LAB55 | W3 cheaper model; W4 ablation |
| 2026-12-28 – 12-31 | | Buffer; reconcile all OpenAI tranches |
| 2027-01 | LAB58 (OpenRouter); draft | W5 open-weight arm and W6 probes on OpenRouter; analysis |
| 2027-02 | arXiv v1 and an ICLR 2027 workshop submission | Draft; ICLR 2027 workshop if a deadline still fits, otherwise revision |
| 2027-03–05 | Revision | arXiv v1 and an ICML 2027 workshop submission at the latest |

### December schedule for the OpenAI runs

**Is it feasible?** 1,350 runs at an assumed 15 minutes each is about 340 agent-hours. At 6 concurrent containers that is about 56 hours of wall time, spread over three weeks. The Ryzen and M5 machines can host the containers; the open questions are elsewhere:

1. **Engineering before the first paid run (week 1).** Terminal-Bench 2.0 must run under pinned Harbor 0.25.0 with each adapter offline, and the lab needs a batch launcher with a concurrency limit. The current pilot tooling runs one authorized trial at a time and reconciles billing before admitting the next. For 1,350 runs this becomes per-tranche accounting: one OpenAI project and key per tranche, a project budget, and a usage export reconciled at the end of each tranche. That is a protocol revision in a new directory under `experiments/common/`; the hash-protected pilot-execution files stay untouched.
2. **API rate limits.** One run is assumed to send about 500K input tokens over 15 minutes, about 35K tokens per minute; six concurrent runs need about 200K TPM on Sol, before retries. The organization's actual limits for each model are **unverified**; the author reads them from the OpenAI limits page before W0. If they are lower, concurrency drops and the schedule stretches.
3. **Pilot turnaround.** The power decision after W1 must be made in one day so W2 can start on 12-14.

**Priority if December runs short.** Funds and days go in this order: W0 → W1 → W2 → W3 → W4. W2 alone (three harnesses on Sol, 40 tasks × 5 repeats) is already a complete paper on the main question; W3 adds the model factor and W4 the ablation.

**Fallback rules, fixed now.**

- An arm is never split across routes. If an arm cannot finish by 12-31, it finishes with fewer repeats: 40 tasks × 3 repeats is the minimum, and its power table is reported as such.
- An arm that cannot reach 3 repeats in December is rerun in full on OpenRouter in January as its own route condition, not merged with the December runs.
- Credits left after W0–W4 (up to ≈ $400 beyond the reserve) are spent only by the pilot's rule (grow the subset) or on LAB60, and only if they can finish before 12-31.

### Re-plan on 2026-12-12

The engineering week finished on 2026-11-28 (`experiments/common/tb2-2026-12/`), and the run-record converter on 2026-12-12. W0 and W1 did not start: no tranche is authorized, and the rate limits, `docker login` and the Ryzen machine's memory are not confirmed. Nineteen days remain for the credits. The schedule below keeps the fallback rules above and moves every date; the upper bounds are wall-clock if every trial used its full timeout at six slots.

| Dates | Step | Needs from the author | Upper bound |
| --- | --- | --- | --- |
| 12-13 – 12-15 | Read TPM/RPM for both models; `docker login` on the Ryzen machine; free W0 checks there (prefetch, oracle, nop, install-only) | Limits, machine access | hours |
| 12-15 – 12-16 | W0, 30 trials, cap $36; reconcile next day | Go for W0, project and key | < 2 h |
| 12-17 – 12-18 | W1, 120 trials, cap $216; power decision by 12-19 | Go for W1 | 11 h |
| 12-19 – 12-24 | W2, 480 trials on Sol | Go for W2 | 44 h |
| 12-24 – 12-29 | W3, 600 trials on `gpt-6.1-terra`, cap $270 | Go for W3 | 55 h |
| 12-29 – 12-31 | Reconcile all tranches; W4 only if W3 finished early | Go for W4 | 11 h at 3 repeats |

**What changes.**

- **W4 becomes conditional.** The ablation compares against W2's Sol baseline, so it cannot move to OpenRouter. If W3 has not finished by 12-29, W4 is dropped from December and WP3 reports harness and model effects without an ablation; A1 then moves to a later study with its own baseline.
- **W3 may shrink first.** If W2 runs past 12-24, W3 runs 3 repeats (the minimum) instead of 5, and the power table says so.
- **Spare credits stay unspent** unless the pilot rule fires before 12-20; growing the subset after that does not fit in December.
- **The main model stays `gpt-6.1-sol`.** OpenAI also lists `gpt-6.2-sol` at the same price (pricing page, 2026-12-11). Switching would undo the offline qualification in `model-refresh-2026-11` and change the plan hash; it is the author's choice, and the default is no switch.

M1 (LAB53 serving noise, local, $0) was due 12-19; it runs on the same Ryzen machine and moves to January so it does not compete with W1–W3 for the slots.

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
