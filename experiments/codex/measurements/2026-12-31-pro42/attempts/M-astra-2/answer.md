Fixed all three modules and added `extra-tests/orders.mjs`.

**Validation**

| Check | Passed | Failed |
|---|---:|---:|
| Initial `node check.mjs` | 2 | 3 |
| Final `node check.mjs` | 5 | 0 |
| Extra tests | All | 0 |

**Cause and fix**

Normalization previously trimmed SKUs without merging duplicates. Reservation immediately deducted each line, leaving partial changes when later validation failed.

- `basket.mjs` merges trimmed SKUs in first-appearance order and rejects unsafe totals.
- `inventory.mjs` validates every merged quantity and stock balance before applying deductions.
- `checkout.mjs` uses the shared reservation path, ensuring direct callers receive the same atomicity guarantees.

Extra tests cover overflow, malformed inputs, duplicate shortages, invalid inventory, read-only properties, and empty orders.

**Limitations:** Atomicity assumes ordinary stock objects with writable integer properties. Adversarial proxies and concurrent external mutations are outside this guarantee.

The contract, original checks, and fixtures remain unchanged.
