Implemented the stock fix in [basket.mjs](solution.patch) and [inventory.mjs](solution.patch). Checkout remains unchanged.

Normalization now trims and merges SKUs before reservation, including checking combined quantities for overflow. Reservation validates all merged items and stock entries before deducting anything, including when called directly.

- Initial `node check.mjs`: **2 passed, 3 failed**.
- Final `node check.mjs`: **5 passed, 0 failed**.
- [Extra tests](solution.patch): passed, covering overflow, invalid input and stock, duplicate reservations, and atomic failure.

The implementation expects ordinary mutable stock objects with writable numeric data properties. Accessor properties are rejected; proxies with side effects cannot be guaranteed atomic.
