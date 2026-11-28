# Personal tools study: five subscriptions, one engineer

Date: 2026-11-28. Document class: author's plan with pre-registered hypotheses, an addition to [research-program.md](research-program.md). Nothing here is a result, and no session has been collected or run.

The author pays for five AI coding products: Codex (ChatGPT plan, $200/month), Claude Code (Claude plan, $200/month), Cursor ($20/month), Antigravity (Google AI plan, $20/month) and OpenCode (OpenCode Go, $10/month). This page turns that personal use into three studies. Their joint contribution is something a harness benchmark cannot produce: tokens, quota and human time per **accepted** task in one engineer's real work, across five products as they are sold.

The studies do not compare harnesses with the model fixed. That is WP3, on API credits. Here the unit of comparison is the **product as bought**: harness, default model and plan together.

## Telemetry available per product

Status as of 2026-11-28. "Unverified" means the fact comes from third-party parsers or forum reports and must be checked on the author's machine before the collector relies on it. A names-only listing of the author's home folder on 2026-11-28 confirmed that these directories exist: `~/.codex/sessions/2026/{10,11}`, `~/.codex/archived_sessions`, `~/.codex/sqlite`, `~/.gemini/antigravity/conversations`, `~/.gemini/antigravity/brain`, `~/.cursor/ai-tracking`, `~/.local/share/opencode`. File contents were not read.

| Product | Local source | Tokens and cache | Subscription quota | Caveats |
| --- | --- | --- | --- | --- |
| Claude Code | `~/.claude/projects/<project>/<session>.jsonl`; OpenTelemetry metrics and events; hooks; status-line JSON | Per message: input, cache write, cache read, output, model ID, timestamp | `/usage` shows session-window and weekly percentages; a machine-readable snapshot is unverified | Transcripts are deleted after 30 days by default (`cleanupPeriodDays`), so raise it before the diary starts. OTel `cost_usd` is an estimate at API prices, not a bill |
| Codex | `~/.codex/sessions/YYYY/MM/DD/rollout-*.jsonl`; OpenTelemetry; `codex exec --json` | `token_count` events: input (includes cached), cached input, output, reasoning | Documented app-server `account/rateLimits/read`: two windows, used percent, reset time (already used by [SN-C01](../experiments/codex/subscription-pilot/README.md)). Rate-limit snapshots inside rollouts are unverified | Cached tokens are counted inside input (OpenAI semantics). Forked sessions duplicate events |
| OpenCode | Local database (SQLite in recent versions, JSON before); `opencode stats`, `opencode export` | Per message: input, output, cache read, cache write, model, provider, cost, finish reason | Depends on the provider; OpenCode itself reports none | The storage path and schema change between versions. Reasoning tokens are not separated (unverified) |
| Cursor | No token counts on disk (unverified); `~/.cursor/ai-tracking` content unknown; hooks for agent events | Only the dashboard CSV export, downloaded by hand: input with and without cache write, cache read, output, model, date | Percent gauge on the dashboard, rounded to 0.1% | On Pro the cost column reads "Included". A forum report from August 2026 describes a model label in the CSV that differs from the UI. No session link |
| Antigravity | `~/.gemini/antigravity/conversations`: SQLite with protobuf blobs, older `.pb` files; hooks | In protobuf `gen_metadata`: input, output (thinking and response), cache write and read, model, recoverable only by unofficial parsing (unverified) | Shown in the UI only | Protobuf field numbers change with updates. Hooks do not expose tokens |

Consequence: token comparisons can use four products; quota comparisons can use two, Codex and Claude Code. Missing values stay `null` with a reason, as everywhere in this lab.

## Terms of use: what may be automated

The rule is to automate **measurement**, not **work**. Reading one's own local files does not access a vendor service. This is the author's reading of the terms, not legal advice; each yellow item is checked against the vendor's current terms before its pilot.

**Green: done in all designs.**

- A local collector that reads the sources above and writes numbers only, without prompt text or code.
- Claude Code and Codex OpenTelemetry sent to a local collector; hooks that write session start, end and task ID.
- Cursor CSV exported by hand once a week; `/usage` and the Antigravity quota indicator read by hand before and after a task.
- Ordinary interactive work in each product.

**Yellow: low volume, sequential, only where the vendor documents it.**

- `codex exec` under a ChatGPT sign-in: non-interactive mode and rate-limit reads are documented; isolation is already designed in SN-C01.
- OpenCode with providers that officially support it as a client (OpenCode Go/Zen, ChatGPT sign-in, Copilot).
- `claude -p` under a Claude plan. Headless mode is documented, but the [Consumer Terms](https://www.anthropic.com/legal/consumer-terms) (version of 2025-10-08, section 3) forbid access "through automated or non-human means, whether through a bot, script, or otherwise" except through an API key or where Anthropic explicitly permits it. **Batch runs of Claude therefore use an API key, never the plan.**
- `cursor-agent -p` and `agy` headless under a personal plan: unverified against Cursor's and Google's terms.

**Red: never.**

- Undocumented endpoints called with session cookies or tokens: scripted Cursor CSV download, `chatgpt.com/backend-api/.../usage`, Antigravity's internal RPC.
- A Claude subscription credential inside a third-party harness.
- Parallel or round-the-clock runs; subscription credentials or caches in public CI.
- Publishing raw transcripts. Only numeric fields and task labels leave the machine.

## Design A: five-tool diary (extends LAB64)

The author works as usual. A collector reads local logs once a day and writes one row per episode: product, observed model, tokens by class, turns, wall-clock, repository, task label. An **accepted task** is a commit that reached the default branch and was not reverted within 14 days. The author's own label is kept as a separate field.

This is observational: the author chooses the product per task, so the diary makes no causal claims about products.

| ID | Hypothesis | Refuted if |
| --- | --- | --- |
| D1 | (P1 on personal work) The profile of an accepted task is within 2× of the vendor profile: 2.8M input tokens, 90% cache hits, 60K output | The median of any of the three is more than 2× away |
| D2 | Cache-read share differs between products by at least 20 percentage points within one task type (personal version of LAB61) | The difference is below 20 points in every stratum |
| D3 | Spend is heavy-tailed: the top 10% of episodes take at least 50% of tokens | The top decile takes less than 50% |
| D4 | Episodes that are never accepted take at least 30% of tokens: the hidden part of the price of an accepted task | Their share is below 30% |

Duration: 8 weeks, 2026-12-07 to 2027-01-31. Author's time: about 5 minutes a day for labels and 1 hour a week for snapshots.

Stop rule: if during the first 2 weeks a product's collector totals differ from its official source by more than 5% in tokens (OTel for Claude Code and Codex, `opencode stats`, the Cursor CSV), that product is excluded from token comparisons. Antigravity numbers are reported as a separate evidence class, "unofficial parsing".

## Design B: randomized N-of-1 trial on the author's backlog (LAB67)

This is a personal version of the METR 2025 design (real tasks, randomly assigned condition). Instead of "with AI or without", it compares products with each other. It is the main candidate for a workshop paper.

1. The author writes 40 real tasks from the author's public repositories, each 20–90 minutes: one paragraph and a checkable acceptance criterion, all written **before** assignment. Strata: bug fix, feature, content and documentation, refactoring.
2. A script assigns a product at random within each stratum and calendar week (blocked randomization against learning effects). The seed and the task list are committed in advance.
3. Primary arms: Claude Code and Codex, the two products with full telemetry and the same $200 tier. Cursor is an optional third arm with token data only; it extends the trial to 60 tasks.
4. Before each task the author records a forecast: minutes and probability of success. After it, the perceived speed-up on a fixed scale.
5. Acceptance: the criterion, CI and a review of the diff after 48 hours, with no trace of the product in the commit message. A random sample of diffs gets a second reviewer or a model judge (LAB20).
6. Auto-update is off for the whole trial; versions and observed models are recorded per task.

| ID | Hypothesis | Refuted if |
| --- | --- | --- |
| B1 | Active human minutes per accepted task differ between products by at least 1.5× | The 95% CI of the ratio lies entirely inside [0.67, 1.5] |
| B2 | Tokens per accepted task differ more than acceptance rates do (H2 on live work) | The ratio of median tokens is smaller than the ratio of acceptance rates |
| B3 | Perceived speed-up does not predict measured minutes (METR's finding, tested on one engineer) | Spearman ρ between rating and measured minutes is at least 0.3 |
| B4 | The author's forecast overestimates the agent | The mean forecast probability is not above the observed acceptance rate |

Power, our estimate: 20 tasks per arm with a log-time standard deviation of about 0.8 detect a ratio near 2× with power near 80%. Acceptance differences are detectable only when large, such as 90% against 50%.

Schedule: task list committed by 2026-12-31; tasks run 2027-01-04 to 2027-02-28; author's time about 40 hours. Stop rule: if fewer than 10 of the first 20 tasks are accepted, the tasks are too hard; the backlog is revised as a recorded protocol revision.

## Design C: quota calibration (extends LAB65 into LAB68)

Five public tasks of this lab (T002, T004 and three tasks from the WP3 subset) run sequentially, at most 5 a day, through Codex on the ChatGPT plan (the prepared SN-C01 condition) and OpenCode on OpenCode Go. 5 tasks × 3 repeats × 2 products = 30 runs.

**API-equivalent cost** of a run = its observed token classes (uncached input, cached input, output, reasoning where reported) priced at the vendor's published API price for the observed model on the run date. This needs no matched API run. Where a WP3 arm happens to match the task, harness and model (for example Codex with the same model on a WP3 task), its billed cost is a cross-check of the pricing, not the conversion itself; T002, T004 and OpenCode have no matching WP3 arm. Claude Code is excluded (see the yellow zone); its conversion comes from the diary.

| ID | Hypothesis | Refuted if |
| --- | --- | --- |
| C1 | (LAB65 on two plans) The API-equivalent dollars per 1 percentage point of weekly quota are stable within ±50% across tasks | The spread is wider than ±50% |
| C2 | A subscription delivers an accepted task at least 5× cheaper than the API-equivalent cost, under both accountings below | The factor is below 5× under either accounting |

C2 uses two accountings, both fixed here so the verdict cannot move with the convention:

1. **Capacity allocation.** Allocated cost of a run = monthly plan price × (weekly-quota points consumed ÷ (100 × weekly windows per billing month)). Weekly windows per month are counted from the plan's reset times for that billing month (≈ 4.35 on average). A run that uses 10 points of one weekly window is allocated 10 ÷ 435 of the monthly fee, not 10%.
2. **Realized utilization.** For the billing month that contains the runs: plan price ÷ all accepted tasks recorded in the diary (design A) for that product in that month, calibration runs included.

The first says what an accepted task costs if the plan is used to capacity; the second says what it cost the author. Both are reported; C2 holds only if both clear 5×.

Schedule: January 2027, after the WP3 runs. Each run needs the SN-C01 authorization and readiness checks; quota deltas below 5 percentage points are reported, not converted.

## Threats to validity

| Threat | Affects | Mitigation |
| --- | --- | --- |
| One participant | External validity of A and B | Claims are framed as N-of-1; protocol and collector are published so others can repeat them |
| The author chooses the product | A | Descriptive statistics only; comparisons only in B |
| No blinding; the author knows the hypotheses | B | Objective acceptance (CI, 14-day revert window), delayed review, second reviewer on a sample |
| Learning and fatigue | B | Blocked randomization by week; week number as a covariate |
| Models, limits and versions change mid-series | A, B, C | Version and observed model in every record; a limit change is a new condition with its date (LAB66) |
| Rounded and shared quota | C, D4 | No other work in the measurement window; target delta of at least 5 points, as in SN-C01; a displayed zero is not zero consumption |
| Third-party parsers are wrong | A | Reconciliation against official sources; Antigravity as its own evidence class |
| Private code and prompts | Publication | Numbers and labels only; B uses public repositories so diffs can be published |

## Publication

A alone is a technical report and a long read, not a paper: self-selection of the product breaks comparisons. **B with A** can make a workshop paper if framed honestly: the contribution is the method (a pre-registered N-of-1 trial for AI coding products), an open collector and the dataset, not "product X beats Y". Candidate venues are workshops on human-AI interaction and AI for software engineering at ICML or NeurIPS; arXiv primary cs.SE with cross-list cs.HC. Workshop names and deadlines are unverified. C is not a paper on its own; it gives WP5 its conversion rate.

## Open items before the first collection

- Collector and episode schema under `experiments/personal-diary/`, with its ledger row, before 2026-12-05 (part of M0).
- Raise Claude Code `cleanupPeriodDays` before 2026-12-07.
- Read-only inventory of field names in the local sources to remove the "unverified" marks.
- Check Cursor's and Google's terms for headless use before any yellow-zone pilot.
