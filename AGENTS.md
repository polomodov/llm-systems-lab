# AGENTS.md

This repository is a lab for reproducible experiments with LLM systems: models, inference engines, hardware, serving, autonomous agents and their harnesses. Agent comparisons run the same agents on the same tasks and record what each harness needed. Read this file as a map; details live in the files it points to.

## What you are working in

- `docs/status.md` — generated run counts and verdicts. Start here for the current state; do not edit it by hand.
- `docs/harbor.md` — map of the Harbor track under `experiments/common/`, what blocks its first paid run, and which files are hash-protected. **Read it before changing `package.json`, `docs/harness-ledger.md` or any file under `experiments/common/`.**
- `docs/method.md` — the experiment protocol: replayable episodes, evidence classes, what a run record must contain.
- `docs/roadmap.md` — the extension plan: campaigns, ablations, new task types, boundary probes, ordered steps with stop criteria.
- `docs/harnesses.md` — the harness matrix and install notes.
- `docs/harness-ledger.md` — the harness ledger. Every component added to a harness for a task gets a row: component → assumption about the model → evidence → date/model → retest trigger → ownership mode.
- `agents/<code>/spec.md` — harness-independent agent specifications (mission, inputs, outputs, boundaries, stop criteria).
- `tasks/<id>/task.md` — replayable episodes; `tasks/<id>/task.json` is the machine-readable descriptor (agent, workspace kind, branch, evaluation, required artifacts, network, setup args) the coordinator reads instead of branching on task ids. `tasks/<id>/check/` holds the hidden check. **Never read or modify `tasks/*/check/` while solving that task.** Never modify `tasks/*/task.md` at all.
- `experiments/<harness>/` — everything harness-specific: config, hooks, launch commands, agent implementations, notes.
- `results/runs/<run-id>/run.json` — one record per run, validated against `results/schema.json`.
- `scripts/new-run.mjs`, `scripts/check.mjs` — create a run record; validate all records and the ledger.

## Conventions

- A run without a record does not exist. Fill every field of `run.json`: harness and its exact version, model and its exact id, permission mode, sandbox kind, turns, tokens, cost, wall-clock, the hidden-check verdict, and what you changed in the harness.
- Numbers carry their conditions. Vendor claims are labeled as claims; our own measurements as ours, with the task id and run id.
- Secrets come only from `.env` through the harness. Do not print, copy or commit them.
- Write only inside `results/runs/<run-id>/` and `experiments/<harness>/` unless the task says otherwise. Task workspaces live in `results/runs/<run-id>/workspace/` and are git-ignored.
- Prefer deleting a harness component over adding one. If you add one, add its ledger row in the same change.
- Checks: `npm run check` validates run records, the ledger, harness version pins (profile ↔ Dockerfile ↔ documentation), task budget contracts, task descriptors and the freshness of `docs/status.md`. Run `mise run verify` before finishing: it runs the tests and this check with the pinned Node and Python, and tests fail on an older system Python. After a change to records or the ledger, run `node scripts/status.mjs --write`. `npm run reconcile` closes `running` records left by a killed coordinator; `npm run capture-sources` snapshots T001 sources for replay; `npm run compare -- --out <file.md>` writes the comparison report.
- A harness version is pinned once, in `experiments/<harness>/harness.json`. Dockerfile and documentation repeat it; the runner compares it with the version the image reports.
- Turn and USD limits belong to `tasks/<id>/task.md`. The runner reads them from the sealed copy of the contract and never carries its own defaults.

## Worktrees and parallel agents

- In an isolated worktree, run one plain command per shell call: Claude Code refuses compound commands it cannot verify stay inside the worktree. Run checks as a single `mise run <task>` (`mise run verify`, `mise run check`) rather than chained `mise exec -- npm …; echo $?` sequences; mise trusts each worktree separately, so in a new worktree run `mise trust` as its own call first. Issue git commands separately, without `git -C` and without chaining. Put a multi-line script in a scratch file under the ignored `.cache/` and run that file instead of a heredoc; do not use `trap`.
- Read a file before editing it (Claude Code's Edit tool rejects unread files), and edit only inside your own worktree, never a sibling's.
- Before fanning out, pilot on 1–2 units (a task, run or file set), state the agent cap, and give each agent one real unit with explicit paths. Search and review agents return findings as text, not files.
- Run mechanical stages at lower reasoning effort and keep the highest for the final judgment. On a usage-limit or quota error, stop launching agents and resume from the finished units.

## Style

- Write documentation, code comments, agent specifications, task contracts and user-facing messages in English. Preserve original research evidence and sealed historical inputs in their source language; translating them would change the experiment. Compatibility parsers and multilingual test data may retain source-language literals. Keep specifications and contracts in plain Markdown without harness-specific syntax.
- Do not invent facts about a harness. If a feature is unverified, say "unverified" and where to verify.
