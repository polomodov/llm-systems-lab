# Observations · OpenAI Codex CLI

## Infrastructure check, 2026-09-20

No real runs yet. Installed `@openai/codex@0.155.1` on `node:24.13.1-bookworm-slim`, Linux/arm64. Image ID: `sha256:a8ee8340e5eba49390da3fe9cd7a58b468e9083f8bb8e27c43301725415ad736`.

The build succeeded. `codex --version` returned `codex-cli 0.155.1`; `codex exec --help` exited with code 0 under UID/GID 1000, with a read-only rootfs and tmpfs `/tmp`, without network access or keys. The CLI warns that PATH aliases are unavailable in HOME under `/tmp`; this did not prevent interface verification. File tools still need a real episode check.

Checking the complete argv without a key under `--network none` started JSONL and repeated failed DNS requests; the test terminated the container after a 20-second timeout. This confirms configuration loading, not API operation or correct authentication handling. No request could leave the container. In the [raw report](smoke/2026-09-20.json), `error=ETIMEDOUT` takes precedence over the Docker client process status.

Parser tests use synthetic events and check literal argv, unsupported mandatory-limit rejection, cache accounting, absence of invented zeros, errors, and truncated JSONL. Next: a recorded episode with an exact selected model ID, proxy transport and tool verification, and an independent verdict.

## Signed-in educational sessions, 2026-12-31

The [42-assignment observation](measurements/2026-12-31-pro42/README.md) uses native Codex CLI 0.180.0-alpha.5.1 on macOS arm64 with ChatGPT authentication. [Assignment IDs and selectors](measurements/2026-12-31-pro42/plan.json) cover delegation (D), model choice (M), reasoning effort (E), history transfer (H) and model judging (J). All use public teaching materials. The pinned API adapter, Harbor slots and SN-C01 remain separate.

Native delegation produced two completed worker launches per team after context-loading errors. Keep those errors in elapsed time. For a future replication, test child context handling in ephemeral mode before collecting timings. Full-history continuation required dropping fresh-session-only flags on resume. The lead trace lacks independently verified backend IDs and child costs. No component was added to the harness or identified for removal.

## Signed-in follow-up, 2026-12-31

The [105-assignment follow-up](measurements/2026-12-31-pro105/README.md) completed 103 full passes. All 18 requested native workers launched and finished with persistent delegation sessions. The solo migration was fastest in all three rounds. Two fresh sessions using prose handoffs missed four facts. [Account differences](measurements/2026-12-31-pro105/usage-deltas.json) show no visible credit decrease and a one-point rise in weekly usage. [Offline replay](measurements/2026-12-31-pro105/EVIDENCE.md) covers all seven families.

## Eight-module delegation and cross-file reviews, 2026-12-31

The [84-assignment study](measurements/2026-12-31-pro84/README.md) recorded 82 full passes. Four workers finished first in all six comparisons on the two larger migrations. All cross-file reviews and recovery exercises passed. Two JSON handoffs missed the same known value. [Shared usage](measurements/2026-12-31-pro84/usage-deltas.json) showed a one-point weekly increase and no visible credit change. [Replay instructions](measurements/2026-12-31-pro84/EVIDENCE.md) cover the four families.

## Delegation by task size and cross-file repairs, 2026-12-31

The [108-assignment study](measurements/2026-12-31-pro108/README.md) recorded 104 full passes. Four workers beat solo in 10 of 18 matched pairs. All 24 repairs passed with zero regressions in the tested cases. Four JSON handoffs omitted the same known name across both question orders. [Account samples](measurements/2026-12-31-pro108/usage-deltas.json) showed a one-point rise in weekly usage and no visible decrease in credits. [Offline verification](measurements/2026-12-31-pro108/EVIDENCE.md) covers the seeds and all saved submissions.

## Worker assignments, interacting defects and JSON field names, 2026-12-31

The [144-assignment follow-up](measurements/2026-12-31-pro144/README.md) recorded 131 full passes. Four workers finished first in five of six rounds. All 36 repairs and 36 reviews passed. Sol omitted Robin in 12 of 12 handoffs using `lead` and recovered it in 12 of 12 using `lead_boat_name`. The [account samples](measurements/2026-12-31-pro144/usage-deltas.json) showed a three-point rise in weekly usage and no visible credit decrease. [Replay](measurements/2026-12-31-pro144/EVIDENCE.md) includes an exhaustive check of the review counterexamples.

## Robin recall across models and review file order, 2026-12-31

The [72-assignment follow-up](measurements/2026-12-31-pro72/README.md) recorded 64 full passes. Terra omitted Robin on all six surveys with `lead` and recalled it in all six with `lead_boat_name`. Astra recalled the name in both conditions. The 24 reviews passed with identical answers across file orders. The three [shared account samples](measurements/2026-12-31-pro72/usage-deltas.json) showed no visible change in credits or weekly usage. [Offline replay](measurements/2026-12-31-pro72/EVIDENCE.md) covers all 72 submissions.
