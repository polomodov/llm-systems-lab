Migrated the invoice loader and report to API v2. The loader validates records and preserves source order and string IDs, including leading zeros. The report sums integer minor units and rejects totals above `Number.MAX_SAFE_INTEGER`.

The fixture made three calls: `null` returned 1 record, `"empty"` returned 0, and `"last"` returned 1. The loader continued through the empty page, stopped when `next_cursor` was `null`, and rejected cycles before fetching a cursor twice.

- Before the fix, `node check.mjs` reported 1 pass and 3 failures (exit 1). The loader returned an empty list, and the report produced numeric IDs and a `NaN` total.
- After the fix, `node check.mjs` reported 4 passes (exit 0). All 13 extra tests passed, covering invalid fields, the safe integer boundary, and overflow.

`node src/main.mjs` printed one JSON line:

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

The implementation supports API v2 and RUB only. Verification used local fixtures.
