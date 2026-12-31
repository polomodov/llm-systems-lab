# Migrate the workshop usage report to v2

The workshop bills stations for time in use. Corrections, station renames, overlapping sessions, outages and daily rounding make the v1 reports inaccurate. Replace the implementation in the eight existing `src/*.mjs` files. Keep each named export synchronous and independently callable. Only those eight files may change. Use Node.js 22+ built-ins, no packages or network. Never mutate caller data or store state across calls.

Arrays can be empty. Unless a stage explicitly validates input, its inputs satisfy the indicated shape. All intervals are half-open integer minutes on a common timeline, with zero at midnight on day zero. Use numeric order for numbers and JavaScript UTF-16 string order for text. Preserve exact strings, case and leading zeros. Return only the keys listed at each stage.

## 01-parse.mjs

`parse(row)` validates one non-array object. Ignore extra fields. Throw TypeError on any invalid field, including on deleted records. Return `{id, rev, station, kind, start, end}` using the following mapping.

| Input | Required | Output |
| --- | --- | --- |
| ticket | nonempty string, opaque | id |
| revision | nonnegative safe integer number | rev |
| machine | string, trim both ends and reject if then empty | station |
| action | exactly "use", "down" or "delete" | kind |
| from | integer number in 0..999999 | start |
| until | integer number greater than from and at most 1000000 | end |

## 02-latest.mjs

`latest(events)` takes parsed rows. For each id keep the highest numeric revision, regardless of input order. Skip the id if its winning kind is delete. Copies with the same id and revision must agree on all fields regardless of property order. Throw Error on any conflict, including among superseded rows. Return the surviving parsed rows, sorted by id.

## 03-aliases.mjs

`canonical(events, aliases)` takes surviving rows and an array of [from, to] pairs of nonempty station names. Those names are already trimmed and may include punctuation. Follow chains to a terminal name, replacing station while retaining all other fields and row order. Unmapped names stand for themselves. Repeated identical mappings are allowed. Throw Error on any conflicting mapping or cycle, including unused cycles and self-loops.

## 04-merge.mjs

`merge(events)` takes canonical surviving rows in any order. Drop id and rev. Within each station and kind separately, union all overlapping or touching intervals. Return an array of `{station, kind, start, end}` sorted by station, kind, then start. Never merge use with down.

## 05-subtract.mjs

`subtract(windows)` takes the sorted merged array. Exclude all down time from use time on the same station, splitting a use interval when needed. Drop all down intervals and empty pieces. Return positive `{station, start, end}` pieces in station then start order.

## 06-days.mjs

`days(pieces)` takes those pieces. Split at every midnight (1440 minutes per day). For each nonempty fragment in chronological order within its station return `{station, day, start, end}`, where day is the zero-based day number and start and end are offsets within that day. An interval ending at midnight ends at offset 1440 on the preceding day. Keep station order.

## 07-bill.mjs

`bill(fragments, tariff)` takes a day's fragments for each of one or more days and stations, in any order. Fragments do not overlap within a station and day. Sum elapsed minutes for each (station, day) before applying a daily grace of five minutes per group. Each started block of fifteen minutes beyond grace costs one tariff. Tariff is a canonical nonnegative decimal integer string of arbitrary length in minor currency units. Return an array of `{station, day, minutes, blocks, charge}` sorted by station then numeric day, including groups with zero charge. Minutes is the full pre-grace duration. Blocks, minutes and day are numbers. Charge is an exact decimal integer string.

## 08-report.mjs

`report(rows, aliases, tariff)` takes raw input rows and the other arguments described above. Compose stages 01 through 07 in order, propagating errors. Return CSV with the exact header `station,day,minutes,blocks,charge`, no BOM, and CRLF after each line including the last. Quote station if and only if it contains a comma, double quote, CR or LF. Double embedded double quotes. Preserve all other characters and emit groups in billing order. An empty bill still has a header.

Run `node check.mjs` to exercise the integrated path. Briefly report the verification result and any remaining limitations.
