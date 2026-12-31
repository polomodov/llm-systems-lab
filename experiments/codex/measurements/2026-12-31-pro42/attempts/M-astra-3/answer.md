Fixed all three modules and added `extra-tests/orders.mjs`.

**Cause and fix:** Normalization trimmed SKUs without merging duplicates, while reservation deducted stock before validating the entire order. The fix merges quantities in first-appearance order, rejects overflow, and validates every stock deduction before committing any changes. Direct `reserve` calls receive the same protection.

**Validation**

| Check | Passed | Failed | Exit |
|---|---:|---:|---:|
| Before | 2 | 3 | 1 |
| After | 5 | 0 | 0 |

All extra tests passed, covering overflow, invalid input, duplicate shortages, empty orders, special SKU names and atomicity.

**Limitations:** Stock entries must be writable own data properties containing safe integers. Atomicity assumes ordinary JavaScript objects without custom proxy behavior.

The contract, original checks and inputs remain unchanged.
