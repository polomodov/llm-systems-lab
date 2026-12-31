Migrated the invoice export to API v2. `src/api.mjs` maps and validates records in page order, preserving string IDs and integer minor units. `src/report.mjs` consumes the mapped fields and rejects totals above `Number.MAX_SAFE_INTEGER`. The CLI prints one JSON line.

The fixture call log was `[null, "empty", "last"]`: the first page returned `"0007"`, the empty page advanced to `"last"`, and the last page returned `"0100"`. Only `next_cursor === null` ends traversal. The cycle fixture made the same three calls and rejected the repeated `"empty"` cursor before fetching it again.

- Before: `node check.mjs` returned 1 pass and 3 failures, exit 1. The client returned an empty list, the report produced numeric IDs and `NaN`, and the cycle went undetected.
- After: `node check.mjs` returned 4 passes, exit 0. Both extra tests passed, covering invalid fields, the maximum safe total, and overflow.

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

Support is limited to API v2 and RUB. Validation used the local fixture and synthetic records.
