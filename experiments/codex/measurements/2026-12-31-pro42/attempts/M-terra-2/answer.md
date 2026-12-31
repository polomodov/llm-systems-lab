Fixed order processing in [basket.mjs](solution.patch) and [inventory.mjs](solution.patch); checkout needed no changes. Normalization now merges trimmed SKUs in first-appearance order and rejects unsafe totals. Reservation validates every merged total before changing stock, including when called directly.

The initial check returned **2 pass / 3 fail**; the final check returned **5 pass / 0 fail**. The additional tests in [order.mjs](solution.patch) also passed.

The implementation assumes ordinary mutable stock objects with writable data properties and safe-integer stock counts. Objects with setters, proxies, or non-writable properties can prevent atomic updates.
