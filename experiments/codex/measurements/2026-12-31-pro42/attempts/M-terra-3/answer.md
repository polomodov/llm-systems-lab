Order processing now merges trimmed SKUs in first-appearance order and checks combined quantities before changing inventory. Reservation validates the full order and stock first, including when called directly, so ordinary rejected orders leave stock unchanged. Checkout required no changes.

The initial `node check.mjs` run reported **2 passed, 3 failed**; the final run reported **5 passed, 0 failed**. The [extra tests](solution.patch) also passed, covering invalid input, overflow, duplicate shortages, unknown SKUs and invalid stock.

The reservation assumes stock is a mutable object with ordinary writable properties; throwing setters, proxies or non-writable properties can prevent atomic updates. It also treats stock quantities as safe integers.
