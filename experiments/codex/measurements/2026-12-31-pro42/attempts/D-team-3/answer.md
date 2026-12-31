Migrated invoice loading and reporting to API v2. The API worker owned `src/api.mjs`, the report worker owned `src/report.mjs`, and I added `extra-tests/contract.test.mjs` and verified the integration. Both workers ran concurrently after the initial launch attempts failed to load the parent context. No conflicting edits or source rework were needed.

The client validates and maps `{ id, amountMinor, currency }` in page order. The report preserves leading zeros in invoice IDs, sums integer minor units, and rejects overflow. The exercise supports RUB and totals up to `Number.MAX_SAFE_INTEGER`. Validation used the local fixture.

Both fixture runs made three calls, `[null, "empty", "last"]`, and returned 1, 0, and 1 records. The client continued through the empty page and stopped when `next_cursor` was `null`. In the cycle run, the last page pointed back to `"empty"`, and the client rejected it before a fourth call.

- `node check.mjs` went from **1 pass, 3 failures** (exit 1) to **4 passes, 0 failures** (exit 0). The baseline showed an empty client result, numeric IDs and a `NaN` report total, and a missed cycle.
- All **11 extra tests** passed, covering invalid records, the largest safe total, and overflow.

`node src/main.mjs` printed:

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```
