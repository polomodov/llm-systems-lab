Migrated the invoice client and report to API v2. The client validates RUB records and preserves their order, leading-zero IDs, and integer minor-unit amounts. Pagination starts at `null`, continues through empty pages, and ends only when `next_cursor === null`. Repeated cursors raise an error before another fetch. The report consumes `amountMinor` and rejects totals above `Number.MAX_SAFE_INTEGER`.

- Initial `node check.mjs` returned 1 pass and 3 failures (exit 1). The client returned `[]`, the report stripped leading zeros and produced `NaN`, and cursor cycles went undetected.
- Final check returned 4 passes (exit 0). All 13 extra tests passed.
- Fixture calls were `[null, "empty", "last"]`, with 1, 0, and 1 records respectively. The cycle fixture made the same three calls and rejected the repeated `"empty"` cursor.

CLI output:

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

Support is limited to API v2 and RUB. Validation used the local fixture and synthetic test cases.
