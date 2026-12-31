# Reading the December 31 evidence

[Protocol](protocol.md) · [Fixed assignment list](plan.json) · [Results](results.csv) · [CLI correction](corrections.md) · [Judge agreement](review/agreement.json)

These are educational runs of the installed native CLI on the Mac. The registered lab coordinator, Harbor, API keys, Docker and their hidden checks were outside this series. The CLI used its existing ChatGPT sign-in. The parent account allowed ordinary use. Each process received only PATH, USER, HOME, TMPDIR and LANG when available. Its current directory was a fresh exercise copy. Web search, plugins, apps, hooks, saved memories and project instruction injection were disabled in the invocation. The sandbox restricts writes but does not establish read isolation from the host. The worktree had unrelated edits when the plan was written.

## What the files mean

Each directory named by an ID in [the plan](plan.json) contains the following evidence.

- `run.json` records the requested model, exact CLI version, sandbox, prompt hashes, argument arrays, event digests, wall-clock seconds per invocation, telemetry, changes and verdict. Look under `invocations` for pre-start errors. Each CLI duration spans launch to process exit. The CSV sums durations across stages, including the rejected command and excluding the pause between invocations.
- Prompt files use the stage names in `run.json`. Input hashes are relative to [the public exercises](../../../../docs/labs/episodes/). J sessions saw a single assigned candidate, episode and rubric. No solver received the teaching answer key. H sessions saw the six sources again at continuation. Both memory conditions generated the matrix. Only summary continuations received the capped text in a new thread. A shared thread ID verifies a resume, without proving that every prior token stayed in context.
- `events.jsonl` is an ordered index of CLI events. Columns are stage, event name and, for items, ID and type, followed where present by tool or activity name, status, exit code and hashed receiver IDs. Thread starts carry the first 16 hex digits of a SHA-256 digest of the thread ID. Raw local streams, working copies and diagnostics stay in ignored private storage. This avoids publishing host paths, thread identifiers, tool outputs and redundant copies of prompts. Raw digests support local cross-checks.
- `answer.md` contains the final message with workspace paths localized and links to archived changes or artifacts. `answer.json` contains a parsed judge response. The originals are hashed before formatting. The handoff, dossier and source registry are retained separately for H. Dossier links use a shared copy of the six [fictional sources](attempts/sources/).
- The 24 code assignments include `initial.json`, a unified `solution.patch` and `evaluation.json` with the external check results. Changes may include solver-written tests. Only the public and separate [contract checks](review/extra.mjs) count toward the code verdict. A pass does not establish completeness beyond these cases. Solver reports of extra tests, parallelism or merge work are self-reports.
- A separate Codex reviewer saw the H artifacts under randomized labels alongside the exercise and sources, without the variant, prompts or checkpoint. It recorded line evidence for each criterion. In J, `match` means agreement with the teaching reference on all five criteria. The candidate's pass/fail verdict is a different field. All three judges are models, so this cannot substitute for human calibration.

## Accounting and replay

Tokens come from the lead CLI's completed turns. Cached input is already included in input. Reasoning tokens are part of output. No independent per-worker billing or full aggregate budget was established. Never convert these numbers to an exact cash price or spend per attempt. Account snapshots bracket usage by the entire account. All comparisons are descriptive, with overlapping local sessions and a small fixed sample. The service did not supply an independently verified response model ID.

To reconstruct a prompt, copy the listed exercise inputs whose hashes match the plan. For J include only the assigned candidate, rubric and episode. Start in that copy, use the argument array recorded in the corresponding run, substitute a private output path for `<output>` and send the stage Markdown through stdin. For full history use the new matrix thread ID at `<session-id>` and the successful continuation command. The failed launch in H-full-1 is retained for audit. New submissions would be a new series and may consume usage.

### Offline verification

From the repository root, the first command verifies the archive, prompts, assignments, decisions and metrics with the pinned Python. The second additionally applies each patch to a fresh private fixture copy, compares file digests, and repeats the checks with Node, Git and macOS sandbox-exec. The replay denies network and file writes to tested code and permits normal host reads. Neither command launches Codex.

```sh
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro42/review/verify.py
mise exec -- python3 experiments/codex/measurements/2026-12-31-pro42/review/verify.py --replay
```
