`node check.mjs` improved from **2 passed, 3 failed** (exit 1) to **5 passed, 0 failed** (exit 0). All five [extra tests](solution.patch) passed.

Checkout previously trimmed SKUs but kept duplicate lines separate. Reservation deducted stock line by line, so a later shortage could leave earlier deductions in place. Checkout now merges trimmed SKUs in first-appearance order and rejects unsafe totals. `reserve` stages cumulative deductions and writes each SKU once after all checks pass, including when called directly.

Atomicity is scoped to ordinary stock objects with own, writable numeric properties. Accessor-backed entries are rejected, and proxies that intercept writes are outside that guarantee.
