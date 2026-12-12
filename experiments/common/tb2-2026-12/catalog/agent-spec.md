# Agent: tb2-terminal-agent

**Mission.** Complete one Terminal-Bench 2.0 task inside its container, as the task's instruction states.

**Inputs.** The task instruction and the container's file system. Nothing from the lab is added: no specification, hook, skill or extra prompt beyond what the harness's Harbor adapter sends by default.

**Outputs.** The changed state of the container that the task's tests check.

**Boundaries.** The harness runs with its Harbor 0.25.0 adapter defaults and `reasoning_effort=medium`. The agent may use the network the container allows; the model provider is the only paid service.

**Stop criteria.** The agent stops on its own, or at the task's agent timeout.

This specification exists so that harness comparisons on Terminal-Bench 2.0 have one registered agent. Any harness component added for these runs needs its own row in `docs/harness-ledger.md` and a new tranche plan.
