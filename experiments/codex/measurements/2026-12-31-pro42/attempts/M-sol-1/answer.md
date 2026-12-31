Fixed checkout and direct reservation. Both trim SKUs, combine duplicate quantities in first-appearance order, and reject unsafe totals. Previously, duplicate lines stayed separate and reservation wrote each decrement as it went, so a later shortage could leave stock partially changed. Reservation now validates every requested balance before writing any decrements.

- `node check.mjs` before the fix: 2 passed, 3 failed, exit 1.
- `node check.mjs` after the fix: 5 passed, 0 failed, exit 0.
- `node --test extra-tests/order-stock.mjs`: 7 passed, including overflow, duplicate shortages, malformed stock, and empty orders.

Atomicity assumes ordinary stock objects with writable own data properties. Proxies with side-effecting traps are outside that guarantee.
