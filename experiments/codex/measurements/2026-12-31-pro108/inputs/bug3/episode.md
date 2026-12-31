# Repair itinerary day labels

A rail planner displays the right clock time but the wrong calendar day on some overnight routes. Repair conversion in both directions and preserve elapsed time through transfers.

Use integer day numbers relative to the same epoch, including negative days. Minutes within a day range from 0 through 1439. All days have exactly 1440 minutes. Each station uses a fixed integer offset east of UTC in [-720, 840], in minutes. This may be a fractional number of hours. UTC plus the offset is the local reading. There are no daylight-saving transitions.

- `toUtc(day, minute, east)` maps a local reading to `[utcDay, utcMinute]`.
- `toLocal(day, minute, east)` maps a UTC reading to `[localDay, localMinute]`.
- `itinerary(start, legs)` starts at a local departure `[day, minute, east]`. Each leg is `[elapsedMinutes, destinationEast]`. Travel starts immediately on arrival. Return an array of local arrival pairs, one per leg, in order. A zero-duration leg can change the offset. Durations range from 0 to 10080 minutes. An empty route returns an empty array. Use the two conversion helpers, which are also tested independently.

Inputs are valid integers and intermediate totals are safely representable. Never mutate inputs or store state between calls. Keep the existing synchronous exports and edit only the existing `src/*.mjs` files. Work with Node.js 22+ built-ins without packages or network. Use `node check.mjs` to reproduce and verify. Briefly explain the fix and checks.
