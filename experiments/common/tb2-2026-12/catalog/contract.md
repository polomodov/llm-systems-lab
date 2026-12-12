# Contract: Terminal-Bench 2.0 episodes

A run record with task `tb2-<name>` is one Harbor trial of the Terminal-Bench 2.0 task `<name>`, as listed in [`../tb2-metadata.json`](../tb2-metadata.json) at the pinned dataset commit. The lab does not copy these tasks into `tasks/`: the instruction, environment and tests belong to the benchmark and are fixed by the commit and the image digest recorded in each run's `inputs/manifest.json`.

- **Instruction and environment:** the task's own `instruction.md` and image, unchanged.
- **Limits:** the task's own agent and verifier timeouts. No turn or USD limit is set per trial; spend is limited by the launcher's per-tranche cap (`../tranches.json`), so `loop.budget_usd` is null.
- **Verdict:** the task's own tests, run by Harbor's verifier. Reward 1 is `pass`, reward 0 is `fail`. A reward counts only when Harbor 0.25.0's error policy treats it as valid: no exception, or the agent exhausted its budget or refused. Any other exception makes the record `aborted`.
- **Not in scope:** the lab's hidden checks and independent evaluator. The benchmark's tests are public; that is a known threat recorded in `docs/research-program.md`.
