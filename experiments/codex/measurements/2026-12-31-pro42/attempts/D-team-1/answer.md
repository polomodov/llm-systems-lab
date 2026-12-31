Migrated the invoice report to API v2. The API worker owned `src/api.mjs` and the report worker owned `src/report.mjs`. They worked concurrently and agreed on an ordered array of `{ id, amountMinor, currency }` records. I integrated both changes and added the extra tests. There were no file conflicts or code rework. The first worker launch failed to load context, so I started both workers with explicit task briefs.

The client starts at `null` and stops only when `next_cursor === null`. The fixture call log was `[null, "empty", "last"]`. Those pages contained 1, 0, and 1 records respectively. The cycle fixture made the same three calls and rejected before requesting `"empty"` again. The report preserves leading zeros and sums integer minor units, rejecting totals above `Number.MAX_SAFE_INTEGER`.

- `node check.mjs` went from **1 passed, 3 failed** (exit 1) to **4 passed, 0 failed** (exit 0). Initially the client returned `[]`, the report coerced IDs and produced `NaN`, and the cycle went undetected.
- All **13 extra tests** passed, covering invalid fields, an empty-string cursor, the exact safe-integer limit, and overflow. Validation used local fixtures and in-memory inputs.

CLI output

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```
