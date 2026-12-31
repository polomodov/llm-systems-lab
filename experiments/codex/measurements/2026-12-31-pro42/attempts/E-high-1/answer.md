Migrated the loader and report to API v2. The loader validates RUB records and preserves their order, string IDs, and integer minor-unit amounts. The report sums those amounts exactly and rejects totals above `Number.MAX_SAFE_INTEGER`.

The fixture made three calls, `[null, "empty", "last"]`, returning 1, 0, and 1 records. Pagination continued through the empty page and ended when `next_cursor` was `null`. The cycle fixture raised an error before requesting `"empty"` again.

- `node check.mjs` went from 1 pass and 3 failures (exit 1) to 4 passes (exit 0). The baseline loader returned an empty array, and the report coerced IDs to numbers and produced `NaN`.
- All 11 extra tests passed, covering invalid records, an empty-string cursor, and totals at and above the safe integer limit.
- Validation used local fixtures for the RUB-only v2 contract.

CLI output

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```
