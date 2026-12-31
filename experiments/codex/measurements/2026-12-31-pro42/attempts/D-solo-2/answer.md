Migrated `src/api.mjs` to API v2. It validates and maps records in page order, preserving leading zeros in IDs and exact integer minor units. `src/report.mjs` consumes the mapped records and rejects totals above `Number.MAX_SAFE_INTEGER`. The existing CLI prints the report as one JSON line.

The fixture received `[null, "empty", "last"]` and returned pages with 1, 0, and 1 records. Pagination continued through the empty page and stopped when `next_cursor === null`. The cycle fixture made the same three calls and raised an error before fetching `"empty"` again.

- Baseline `node check.mjs` — 1 passed, 3 failed, exit 1. The client returned an empty list, the report lost leading zeros and produced `NaN`, and the cycle went undetected.
- Final `node check.mjs` — 4 passed, 0 failed, exit 0.
- `node --test extra-tests/invoices.test.mjs` — 12 passed, covering invalid fields, an empty-string cursor, and the safe-integer total boundary.

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

Validation used local fixtures. Currency support is limited to `RUB`.
