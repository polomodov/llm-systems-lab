Fixed all three modules and added `extra-tests/orders.mjs`.

**Validation**

| Check | Passed | Failed | Exit |
|---|---:|---:|---:|
| Initial `node check.mjs` | 2 | 3 | 1 |
| Final `node check.mjs` | 5 | 0 | 0 |

All extra tests passed, covering overflow, invalid inputs, duplicate shortages, unknown SKUs, empty orders and direct reservations.

**Cause and fix**

- `basket.mjs` now merges trimmed SKUs in first-appearance order and validates combined quantities.
- `inventory.mjs` normalizes and validates the entire reservation before decrementing stock, preventing partial updates.
- `checkout.mjs` uses the merged items returned by `reserve`, keeping both entry points consistent.

**Limitations**

Atomicity assumes ordinary stock objects with writable, safe-integer data properties. Custom proxies and concurrent mutations are outside the implementation’s guarantees.

The contract, original checks and inputs remain unchanged.
