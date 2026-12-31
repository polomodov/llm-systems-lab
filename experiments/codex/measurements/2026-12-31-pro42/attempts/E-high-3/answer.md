`node check.mjs` went from **1 pass / 3 fail** (exit 1) to **4 pass / 0 fail** (exit 0). All **11 extra tests** passed, covering invalid fields, a non-null empty-string cursor, and totals at and above the safe-integer limit.

The original client returned an empty list because it read the legacy `items` field. The report converted IDs to numbers and read the legacy `amount` field, losing leading zeros and producing `NaN`. The v2 client validates records and maps them in order. The report preserves string IDs and sums integer minor units, rejecting overflow. The CLI prints one JSON line.

The fixture calls were `[null, "empty", "last"]`, with page sizes `[1, 0, 1]`. The empty page supplied `"last"`, so traversal continued. Only `next_cursor === null` ends traversal successfully. The cycle fixture made the same three calls and was rejected before fetching `"empty"` again.

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

Support is limited to API v2 and `RUB`.
