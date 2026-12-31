Migrated the invoice export to API v2. The client validates records and preserves their order, string IDs, and integer minor-unit amounts. The report consumes those records and rejects totals above `Number.MAX_SAFE_INTEGER` before adding them.

The fixture received three calls in order: `[null, "empty", "last"]`, returning 1, 0, and 1 records. The client continued through the empty page and stopped when `next_cursor` was `null`. With the cycle fixture, it raised an error before requesting `"empty"` again.

- Baseline check — 1 passed, 3 failed, exit 1. The client returned an empty list, the report used legacy fields, and cursor cycles went undetected.
- Final check — 4 passed, 0 failed, exit 0.
- Extra tests — 13 passed, covering invalid fields, an empty-string cursor, and the total at and above the safe-integer limit.

The CLI printed one JSON line:

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

The migration is scoped to the v2 contract and RUB invoices. Validation used the local fixture and synthetic test inputs.
