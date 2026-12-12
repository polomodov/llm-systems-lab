# Terminal-Bench 2.0 study tooling (December 2026)

This directory prepares the paid WP3 study from [research-program.md](../../../docs/research-program.md#workshop-grade-study): Codex, mini-SWE-agent and Pi on the OpenAI API, on a 40-task subset of Terminal-Bench 2.0, run through Harbor 0.25.0 at the commit locked in [`harbor-interop/lock.json`](../harbor-interop/lock.json). It is a new protocol revision. The hash-protected `pilot-execution`, `harbor-native-*` and `harbor-interop` files are only read.

**State on 2026-12-12: prepared, not authorized.** No model request has been made from this directory. Every tranche needs Alex's explicit go and an authorization file (below).

## Files

| File | What it is |
| --- | --- |
| [`tb2-metadata.json`](tb2-metadata.json) | Snapshot of the 89 tasks as pinned Harbor's `registry.json` lists them: repository commit, path, difficulty, category, timeouts, resources, image tag and, where resolved, image digest and platforms. Public `task.toml` metadata only; no tests or solutions were read |
| [`snapshot.py`](snapshot.py) | Rebuilds that snapshot from a Harbor checkout and a Terminal-Bench 2 checkout placed in the ignored `.cache/tb2-snapshot/` (network step) |
| [`subset.py`](subset.py), [`subset.json`](subset.json) | Seeded stratified draw: the 40 study tasks and the 5 W0 qualification tasks. `--check` proves the committed file is the draw |
| [`tranches.json`](tranches.json) | W0–W4: arms, repeats, target and cap in USD, harness pins (read from each `experiments/<harness>/harness.json`), model slots and reserve per running trial |
| [`launcher.py`](launcher.py) | Batch launcher: plan, image prefetch and the authorized run with a concurrency limit, a spend cap and a kill switch |
| [`accounting.py`](accounting.py) | Per-tranche summary by arm and reconciliation against the OpenAI costs export |
| [`W0.md`](W0.md) | The qualification protocol and its pass criteria |
| [`freechecks.py`](freechecks.py) | W0's free checks (oracle, nop, install-only per harness) as Harbor jobs with no API key, judged into a report |
| [`records.py`](records.py), [`catalog/`](catalog/registration.json) | Converter from finished, reconciled trials to lab run records (`results/runs/`), and the registered agent and contract those records cite |
| [`authorization.example.json`](authorization.example.json), [`machines.example.json`](machines.example.json) | Templates |
| [`test_tb2.py`](test_tb2.py) | Offline tests, standard library only: `python3 -m unittest discover -s experiments/common/tb2-2026-12` |

## The subset

The draw is fixed by the seed string in `subset.py`, committed before any run. Strata are the benchmark's own difficulty labels with proportional largest-remainder allocation: 2 easy, 25 medium, 13 hard out of 4, 55 and 30. The W0 tasks come from the 49 tasks outside the subset, so qualification never touches a study task.

What the draw contains, from `subset.json`: 13 software-engineering tasks, the rest spread over nine categories. Agent timeouts are set by each task: 29 of the 40 allow at most 1,800 s, 11 allow more, and the longest allows 12,000 s. The sum is 22 hours per arm and repeat. The research program assumed 15 minutes per run; the timeouts make that an optimistic average, see [Wall-clock](#wall-clock).

## Launch sequence

1. **Images.** `python launcher.py prefetch --tranche W1 --machines machines.json --machine ryzen` pulls each task image once and checks it against the snapshot digest. Anonymous Docker Hub pulls are rate-limited (a 429 stopped the first oracle check in the cloud), so pull ahead, log in with `docker login` on each machine, and let Harbor reuse the local image.
2. **Plan.** `python launcher.py plan --tranche W0 --machines machines.json` prints trials per machine, each machine's share of the cap and the plan hash. `--json` prints every trial.
3. **Project and key.** One OpenAI project per tranche, with a project budget at the tranche cap and one API key used by nothing else. The key goes into `OPENAI_API_KEY` in the shell that starts the launcher; it is never written to a file in this repository.
4. **Authorization.** Copy `authorization.example.json` to `authorizations/<tranche>.json` and fill in the plan hash from step 2, the project ID, the key ID (not the key), the cap, an expiry and the reference to Alex's approval message. The launcher refuses to start if any of these do not match, if the plan changed after approval, or if a model slot is still unchosen. File options take names, not paths: `--machines` reads from this directory, `--authorization` from `authorizations/`, `--costs` from `billing/`.
5. **Run** on each machine: `python launcher.py run --tranche W0 --machines machines.json --machine ryzen --authorization W0.json`. Output goes to the ignored `.cache/tb2-2026-12/<tranche>/<machine>/`: `ledger.jsonl`, one Harbor job per trial, and Harbor's own logs. Rerunning the same command resumes; finished trials are not run again.
6. **Stop.** `touch .cache/tb2-2026-12/<tranche>/<machine>/STOP` stops admission; running trials finish and are recorded.
7. **Reconcile** after the last trial and once billing has settled (see below): `python accounting.py reconcile --tranche W0 --authorization W0.json --costs costs-W0.json`, with the export saved as `billing/costs-W0.json`. The next tranche starts only after this reports `reconciled` and Alex says go.
8. **Records** (W1 onward): `python records.py convert --tranche W1 --machine ryzen --authorization W1.json --costs costs-W1.json [--usage usage-W1.json]`, then `node scripts/check.mjs` and `node scripts/status.mjs --write`. See [Run records](#run-records).

## Spend control

- **Cap per machine.** The tranche cap is split between machines in proportion to their trials. Before each trial, observed cost plus a reserve for each running trial (USD 4 for Sol, USD 1 for the cheaper model, from `tranches.json`) must stay within the machine's share. A trial whose cost the harness does not report keeps its reserve.
- **OpenAI project budget** is the second line. Whether it stops requests in flight or only alerts is **unverified**; treat it as an alert and rely on the launcher's cap.
- **No harness-level cost limits.** mini-SWE-agent has a cost limit option and Pi a turn limit; using them would give harnesses different stopping rules, so all three run with their defaults and spend is limited only by the launcher. Task agent timeouts apply to every harness equally.
- **Errors.** Harbor retries are off. Three infrastructure errors in a row (anything but agent or verifier timeouts) stop admission, because a revoked key, a rate limit and a broken image all look like that.
- **Billed spend is the number of record.** Harness-reported `cost_usd` is a cross-check. The costs export for the tranche's project is fetched with an admin key:

```bash
curl -s "https://api.openai.com/v1/organization/costs?start_time=<unix>&group_by=project_id&limit=180" \
  -H "Authorization: Bearer $OPENAI_ADMIN_KEY" > experiments/common/tb2-2026-12/billing/costs-W0.json
```

The response shape assumed by `accounting.py` (buckets with `results[].amount.value` and `project_id`) follows OpenAI's Costs API reference and is **unverified** against a live export; W0 checks it.

## Concurrency and machines

`machines.json` lists each machine's slots and platform. Every trial of a task runs on the same machine, so the machine is nested in the task and absorbed by the task effect in the analysis. Each machine runs its own launcher with its own slots.

All 89 Terminal-Bench 2.0 images are `linux/amd64` only (Docker Hub manifests, 2026-11-28; digests in `tb2-metadata.json`). On the M5 they would run under emulation, which is slower and may hit task timeouts that native runs would not. The default is all six slots on the Ryzen machine. It has 128 GB of unified memory (Alex, 2026-12-12), so memory does not bind: two tasks ask for 4 CPUs and 8 GB, three for 2 CPUs and 4 GB, the rest for 1 CPU and 2–4 GB, so even six of the largest need 48 GB. CPU (16 cores) and the API rate limits set the slot count; more than six slots is possible only if W0 shows neither binds. The M5 joins with `"emulate_amd64": true` only after W0 shows its trials finish within the timeouts; the ledger records the machine of every trial.

**Rate limits.** Six concurrent Sol trials are estimated at about 200K TPM. The organization's actual limits are **unknown** until read from the OpenAI limits page. If they are lower, lower the slots: the launcher does not throttle tokens.

## Wall-clock

Upper bound if every trial used its full agent timeout, at six slots: W1 ≈ 11 h, W2 ≈ 44 h, W3 ≈ 55 h. Real trials usually end earlier; W0 and W1 give the first measured durations. The December calendar in the research program fits even the upper bound if machines run unattended.

## What is still unverified

- Codex 0.167.0, mini-SWE-agent 2.4.6 and Pi 0.73.1 installed by Harbor's own agents inside Terminal-Bench images. The earlier `harbor-native-2026-11` pilot used prebuilt immutable images instead; installing at setup needs network in the setup phase and is a different condition. W0 checks the install and records the reported version.
- That the `reasoning_effort` keyword maps to the same effort in each adapter.
- Cost reporting per harness: which adapters fill `cost_usd` and token counts for these models.
- `gpt-6.1-terra`'s prices: read from a pricing table whose tier the page does not label; W0's bill confirms them.
- That every adapter writes an ATIF `agent/trajectory.json`; `records.py` counts turns from it and leaves them null with a reason where it is missing.

## Run records

`records.py` writes one `results/runs/<date>-tb2-<trial>/` per finished trial, after the tranche reconciles against the bill. It refuses W0 (qualification does not count), an unreconciled tranche, a ledger run under a plan other than the authorized one, current inputs that differ from the executed ones (the plan hash, the input-file hashes the launcher writes into the ledger's `start` event, and each trial's saved Harbor job config are all checked), anything shaped like an API key, and an existing record with different content. A trial for which Harbor wrote no result still gets a record: `aborted`, with the ledger's `finished` event as evidence and the pinned harness version marked as not observed.

- **Identity.** Task `tb2-<name>` (a dot in a name becomes a hyphen: `install-windows-3.11` → `tb2-install-windows-3-11`), agent `tb2-terminal-agent` from [`catalog/`](catalog/agent-spec.md). `scripts/lib/records.mjs` accepts these only for the three registered harnesses and for task names in the snapshot.
- **Verdict.** Reward 1 is `pass`, 0 is `fail`, under Harbor 0.25.0's error policy: a reward counts with no exception or when the agent exhausted its budget (timeout, context or output limit) or refused. Any other exception, including a verifier timeout, makes the record `aborted`. The launcher's infrastructure-error streak uses the same classification.
- **Inputs.** `inputs/manifest.json` pins the trial, plan hash, hashes of `tranches.json`, `subset.json`, the snapshot and the Harbor lock, the task's image digest and timeouts, the Harbor job config, the lab commit from the launcher ledger, the authorization's project and key IDs, and the tranche's reconciliation. `compare.mjs` groups TB2 records by task, dataset commit and Harbor lock.
- **Evidence.** `evaluation/result.json` is Harbor's trial result, byte for byte.
- **Trace.** By default `trace/pointer.json` names the trajectory in the machine's `.cache/`, with size and SHA-256; `--copy-trajectory` copies it in. 1,200 full trajectories are too large for git; where to archive them for the paper (a release asset or a dataset upload) is still open.
- **Cost.** `loop.cost_usd` is the harness-reported figure; billed spend is per tranche, in the manifest's reconciliation.
