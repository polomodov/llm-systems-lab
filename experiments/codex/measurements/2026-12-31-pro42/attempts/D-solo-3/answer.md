Migrated the invoice client and report to API v2. The client preserves record order and string IDs, validates invoice fields, and follows cursors through empty pages. Only `next_cursor === null` ends traversal. A repeated cursor raises an error before another request. The report sums integer minor units and rejects totals above `Number.MAX_SAFE_INTEGER`.

`node check.mjs` went from **1 pass / 3 fail** (exit 1) to **4 pass / 0 fail** (exit 0). All 13 extra tests passed, including invalid fields and total overflow.

The fixture call log was `[null, "empty", "last"]`, with page sizes `1, 0, 1`. The cycle case made the same three calls and raised an error when `"last"` pointed back to `"empty"`.

CLI output:

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

Support is limited to v2 and `RUB`. Validation used the local fixture and synthetic test inputs.
