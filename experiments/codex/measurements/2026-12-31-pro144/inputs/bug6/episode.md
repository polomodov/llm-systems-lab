# Repair partial shipments and returns

An inventory report sometimes loses track of which lots were shipped. Customers can request more units than are available and can return parts of the same shipment several times. Repair each public function. The simulator and other callers depend on the helpers independently.

Stock is an array of `[lotId, product, lastDay, units]` rows in receiving order. Lot IDs are unique. All IDs and product names are nonempty case-sensitive strings. Days, stock counts and quantities are nonnegative safe integers. All intermediate totals fit in safe integers. Preserve every stock row in its original order even when expired or empty.

- `pick(stock, day, product, quantity)` ships as much of the requested product as possible. A lot is eligible through its last day, inclusive. Choose earlier last days first and break ties by receiving order. Return `{ stock, pulled, short }` with the reduced stock, a list of positive `[lotId, units]` allocations in shipping order, and the quantity unfilled. Leave no backorder.
- `putBack(stock, pulled, quantity)` receives the outstanding allocations of one order in shipping order. Each lot in that list exists in the stock and occurs once. Restore up to the requested quantity, working from the last allocation backwards. Restore units to the original lots even if now expired. Return `{ stock, pulled, rejected }` with updated stock, the remaining positive allocations in shipping order and the quantity that could not be returned.
- `simulate(stock, events)` uses those helpers to process an event array in order. Days never decrease. A shipment is `[day, "ship", orderId, product, quantity]` with a new order ID. A return is `[day, "return", orderId, quantity]`. An unknown order or one with nothing outstanding rejects the entire return. Each order can only return units it still has. Restored units become available immediately under the usual eligibility rules.

Return `{ stock, log, outstanding }` from simulate. The log has one `[orderId, unfilledOrRejected]` pair per event, including zeros. Outstanding is an array of `[orderId, pulled]` pairs in shipment order for just the orders with allocations left.

Keep the synchronous named exports, leave all arguments unchanged and retain no state between calls. Use only Node.js built-ins and edit only existing `src/*.mjs` modules. No network or packages. Reproduce the discrepancy with `node check.mjs`, verify the repair and summarize the cause and checks.
