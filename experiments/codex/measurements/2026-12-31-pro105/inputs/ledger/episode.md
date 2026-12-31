# Reconcile marketplace payments

Implement the named synchronous function `reconcile(events)` in `src/ledger.mjs`. Process one ordered event array from scratch per call, preserving input objects. Every event is a plain object of one of two shapes.

- A capture is `{id, kind: "capture", amount, fee}`.
- A refund is `{id, kind: "refund", target, amount}`. The target is the event ID of an earlier accepted capture.

All fields are strings, all listed fields are present, and there are no others. Property order can vary. IDs and targets are nonempty, case sensitive and opaque. Monetary values represent minor units. A valid amount is a canonical, positive, unsigned base-ten integer string of at most 30 ASCII digits, without leading zeros. A valid fee follows the same rule but may also be `"0"`. Use exact arithmetic and return canonical decimal strings for money, including zero.

Apply these rules in order for each event, with zero-based indices.

1. An ID already accepted with identical field values is an ignored retry. Record its index in `ignored`. Any other reuse of an accepted ID is a `conflict` rejection, even for a different event kind. Only accepted events reserve IDs.
2. Reject invalid amounts or invalid capture fees (including fees greater than the amount) as `invalid`.
3. Reject a refund lacking an accepted capture for its target as `unknown`. Reject one exceeding that capture's remaining gross balance as `excess`.
4. Otherwise accept the event. Rejections and ignored retries never change balances. Never process an earlier rejection automatically.

For each capture track cumulative gross refunds R and cumulative fee returned F. After each accepted refund, F is the nearest integer to `originalFee * R / originalAmount`. An exact half rounds to the nearest even integer. The fee returned by a single refund is the increase in F. This rule must also settle the entire fee on full repayment.

Return exactly `{captures, refunds, rejected, ignored}` with four arrays in their respective input orders. Capture rows are `{id, grossLeft, feeLeft}` at the end, including closed balances. Refund rows are `{id, feeReturned}` for accepted refunds. Rejections are `{index, reason}`. Ignored entries are integer indices. No other rows appear.

Edit only `src/*.mjs`. Use Node 22+ built-ins without packages or network. Run `node check.mjs` for an example. Stop after checking your solution and explaining idempotency and the rounding rule.
