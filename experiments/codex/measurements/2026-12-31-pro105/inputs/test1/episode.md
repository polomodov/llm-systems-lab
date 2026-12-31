# Apportion a payment

## Assignment

Write only `test.mjs`. Use static imports of `node:assert/strict` and `./subject.mjs` and plain synchronous assertions at module scope. Use no other imports, files, external services, timers, randomness, source inspection or implementation details. Work only through the public function. Leave this document and the supplied implementation unchanged.

Run `node test.mjs` and stop once the suite passes on the supplied reference. Make the tests deterministic and compact. We run them again against independent faulty versions in fresh processes. A correct test suite passes the reference and rejects as many distinct behavioral faults as possible. A test failure must raise an uncaught exception. In the final message summarize your coverage and limitations.

## Public contract

`allocate(cents, weights)` returns a new array of integer amounts in input order. Neither argument may be modified. The inputs are a nonnegative safe-integer Number and a nonempty dense Array of nonnegative safe-integer Numbers containing at least one positive entry. A zero amount is valid. Invalid arguments throw `RangeError`. Errors need no specific message. You may assume that all arrays are dense, all arguments are ordinary data, and no argument contains a proxy or custom getter.

Give each entry the floor of its exact proportional share of the amount. Distribute the remaining cents, one per entry, in decreasing order of fractional remainder. Earlier input positions win ties. Zero weights receive nothing. The output sums to the amount, even if the sum of the weights or intermediate multiplication exceeds the safe-integer range. For example, allocating 5 cents to weights `[3, 2, 1]` yields `[2, 2, 1]`.
