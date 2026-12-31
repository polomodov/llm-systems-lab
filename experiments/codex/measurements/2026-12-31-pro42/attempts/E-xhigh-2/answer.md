Migrated invoice loading and reporting to API v2. The client validates RUB records and preserves their order and string IDs, including leading zeros. The report sums integer minor units and rejects totals above `Number.MAX_SAFE_INTEGER`. The CLI prints one JSON line.

Pagination starts with `fetchPage(null)` and ends only when `next_cursor === null`. The fixture calls were `[null, "empty", "last"]`, returning 1, 0, and 1 records. In the cycle fixture, the client rejected the repeated `"empty"` cursor before fetching it again.

- `node check.mjs` before changes: 1 pass, 3 failures, exit 1. The client returned an empty array, the report misread v2 records, and cycles went undetected.
- `node check.mjs` after changes: 4 passes, exit 0.
- `node --test extra-tests/invoices.test.mjs`: 12 passes, covering invalid fields, strict cursor termination, and the total limit.

```json
{"invoiceIds":["0007","0100"],"count":2,"totalMinor":1500,"currency":"RUB"}
```

Validation used local fixtures and test inputs. The implementation supports API v2 and RUB only.
