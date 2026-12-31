Migrated `src/api.mjs` to validate RUB records and return them in page order with string IDs and exact integer minor-unit amounts. `src/report.mjs` consumes those mapped fields, preserves leading zeros, and rejects totals above `Number.MAX_SAFE_INTEGER`. The exercise supports RUB only.

The fixture received three calls, `[null, "empty", "last"]`, returning 1, 0, and 1 records. Traversal continued through the empty page and stopped when `next_cursor` was `null`. The cycle fixture made the same three calls and raised an error before requesting `"empty"` again.

- `node check.mjs` went from 1 pass / 3 fail (exit 1) to 4 pass / 0 fail (exit 0). The baseline returned an empty client array and an incorrect report.
- All 11 extra tests passed, covering invalid fields, an empty-string cursor, the maximum safe total, and overflow.

CLI output

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```
