Checkout now trims SKUs, merges duplicates in first-appearance order, and rejects unsafe totals. Previously, reservation deducted stock line by line, so a later failure could leave earlier deductions in place. Now `reserve` checks cumulative demand before writing any deductions, including when called directly.

- `node check.mjs` went from **2 passed, 3 failed** (exit 1) to **5 passed, 0 failed** (exit 0).
- All **6 extra tests** passed, covering empty orders, SKU ordering, invalid inputs, and direct reservation failures.

Atomicity assumes an ordinary stock object with writable numeric data properties for the requested SKUs. Proxies and accessor-backed stock are outside that guarantee.
