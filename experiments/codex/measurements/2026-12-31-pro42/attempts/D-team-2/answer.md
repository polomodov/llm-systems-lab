Migrated the invoice loader and report to API v2. `node check.mjs` went from **1 pass / 3 fail** (exit 1) to **4 pass / 0 fail** (exit 0). Initially, the loader returned an empty array, the report stripped leading zeros and produced `NaN`, and cursor cycles went undetected.

- The API worker owned `src/api.mjs`. The loader starts at `null`, preserves record order, validates invoice fields, and returns `{ id, amountMinor, currency }`. Pagination ends only when `next_cursor === null`. A repeated cursor raises an error before another fetch.
- The report worker owned `src/report.mjs`. The report consumes that interface, preserves string IDs, and rejects overflow before adding an amount that would exceed `Number.MAX_SAFE_INTEGER`.
- I integrated both changes and added `extra-tests/invoices.test.mjs`. All 12 extra tests passed, covering invalid fields, an empty-string cursor, and the safe-integer limit. The two workers ran concurrently after a spawn retry. Integration required no conflicting edits or code rework.

The fixture call log was `[null,"empty","last"]`, with page sizes `1 → 0 → 1`. The cycle fixture raised after those same three calls, before fetching `empty` again.

CLI output:

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

The implementation supports API v2 and RUB only. Validation used the local fixture and synthetic test inputs.
