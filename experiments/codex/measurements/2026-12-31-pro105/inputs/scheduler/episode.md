# Plan a single machine's shift

Implement the synchronous named export `plan(jobs, outages)` in `src/plan.mjs`. Find the exact best sequence on one machine. Jobs are optional and indivisible. Each can be done at most once.

Each job has fields `{id, ready, length, due, reward, needs}`. IDs are distinct nonempty case-sensitive ASCII strings. Time starts at zero. All times and rewards are nonnegative integers at most 100,000. Lengths are positive. Each job must start at or after `ready`, finish at or before `due`, and follow every job named by ID in its `needs` array. A missing prerequisite or a dependency cycle can make jobs impossible. Other jobs remain available. There are at most ten jobs.

Outages are positive-length half-open intervals `[start, end)` given as pairs of integers. They can be unsorted, overlapping, nested or touching. A job may end when an outage begins or start when one ends. Jobs cannot overlap each other or any outage. For any chosen sequence, place each job at its earliest possible integer start following the previous job and satisfying its constraints. A later-ready job can be chosen before a ready job.

Prefer the schedule with the highest total reward. Break ties in this order.

1. More completed jobs.
2. Earlier finish of the last job.
3. Lexicographically smaller sequence of IDs. Compare the first differing ID using JavaScript string ordering.

Return exactly `{reward, finish, slots}`, where `slots` is an ordered array of `{id, start, end}` objects. An empty schedule has reward and finish zero. Preserve the inputs and use no global state between calls.

Edit only `src/*.mjs`. Use Node 22+ built-ins without network or packages. Run `node check.mjs` for examples. Stop after verifying the implementation and briefly explaining the optimization and tie-breaking strategy.
