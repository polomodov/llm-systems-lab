Migrated the API client to v2 and updated the report to preserve invoice order and string IDs, including leading zeros. The client validates each record, and the report sums integer minor units with an overflow check. The CLI prints one JSON line.

Pagination starts at `null` and ends only when the response returns `next_cursor: null`. The fixture made three calls, `[null, "empty", "last"]`, with record counts `[1, 0, 1]`. The cycle fixture made the same three calls and raised an error before requesting `"empty"` again.

`node check.mjs` went from **1 pass / 3 fail** (exit 1) to **4 pass / 0 fail** (exit 0). All three extra tests passed, covering invalid fields, an empty-string cursor, and the safe-integer total boundary.

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

Scope is API v2 and RUB only. Validation used the local fixture and synthetic pages.
