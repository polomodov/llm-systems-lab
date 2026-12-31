# Replay a bounded cache

## Assignment

Write only `test.mjs`. Use static imports of `node:assert/strict` and `./subject.mjs` and plain synchronous assertions at module scope. Use no other imports, files, external services, timers, randomness, source inspection or implementation details. Work only through the public function. Leave this document and the supplied implementation unchanged.

Run `node test.mjs` and stop once the suite passes on the supplied reference. Make the tests deterministic and compact. We run them again against independent faulty versions in fresh processes. A correct test suite passes the reference and rejects as many distinct behavioral faults as possible. A test failure must raise an uncaught exception. In the final message summarize your coverage and limitations.

## Public contract

`replay(capacity, operations)` starts with an empty least-recently-used cache on each call. Return an object `{ reads, keys }`. The reads array lists the lookup results in operation order. The keys array lists the surviving keys from least to most recently used immediately after the final operation. Never modify the inputs.

Each operation is one of these tuples.

- `[time, "put", key, value, ttl]` overwrites any previous value and lifetime of that key. With positive TTL the new entry is the most recently used. If capacity would be exceeded, evict the least recently used entry. Zero TTL deletes the previous value and occupies no space.
- `[time, "get", key]` appends the existing value to reads and marks that entry most recently used, without extending its expiry. A miss appends `null`.
- `[time, "drop", key]` removes the key if present and produces no read.

A put at time t with positive TTL d lives for the half-open interval [t, t+d). Remove expired entries before **every** operation. Equal-time operations follow array order. Capacity may be zero. Keys are arbitrary case-sensitive strings and values are integers, including zero. Inputs are always valid, times never decrease, and all numbers and time sums are safe integers. Capacity, time and TTL are nonnegative.
