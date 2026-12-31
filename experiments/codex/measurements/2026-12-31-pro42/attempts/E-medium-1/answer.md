Migrated the invoice client and report to API v2. The client validates RUB records and preserves their order and string IDs. The report sums integer minor units and rejects totals outside JavaScript’s safe integer range. [Client](solution.patch) · [Report](solution.patch)

- `node check.mjs` before the fix had 1 pass and 3 failures, exit 1. The client returned an empty list, the report lost leading zeros and produced `NaN`, and cursor cycles went undetected.
- `node check.mjs` after the fix had 4 passes and 0 failures, exit 0. All 12 extra tests passed, covering invalid fields, an empty-string cursor, and the safe-integer boundary. [Extra tests](solution.patch)

The fixture call log was `[null, "empty", "last"]`, with page sizes `1, 0, 1`. The empty page advanced to `"last"` because only `next_cursor === null` ends traversal. In the cycle fixture, `"last"` pointed back to `"empty"` and the client rejected it before a fourth call.

`node src/main.mjs` printed:

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

Validation used the local fixture and test doubles. The implementation supports RUB under the v2 contract.
