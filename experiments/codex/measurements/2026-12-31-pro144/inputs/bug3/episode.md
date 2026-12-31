# Repair a sparse sheet after structural edits

A spreadsheet reports totals for previous revisions. Editing rows, copying selections or mixing positive and negative values can produce the wrong rows and statistics. Keep the existing synchronous APIs.

The sheet starts empty and extends indefinitely down and to the right. A cell is `[row, column, value]`. Coordinates start at zero. Values are signed integers including zero. A blank cell has no stored entry. Cell lists have unique coordinates and are sorted by increasing numeric row and then increasing numeric column. Rows, columns and rectangle dimensions can reach a billion. Process the sparse data without enumerating all blank cells. Counts, coordinates and sums are safely representable integers.

- `reshape(cells, axis, at, delta)` applies one structural edit and returns the new sorted cell list. The axis is `"row"` or `"column"`. A positive delta inserts that many blank rows or columns immediately before index `at`. A negative delta removes exactly `-delta` rows or columns beginning at `at`, closing the gap. Delta is never zero.
- `snapshot(edits, revision)` returns the sorted cell list after all commands up to and including the specified revision. Commands have nondecreasing nonnegative integer revisions. Apply commands in array order, including all commands at the same revision.
  - `["set", rev, row, column, value]` writes the value. A null value clears that cell.
  - `["reshape", rev, axis, at, delta]` uses the public structural helper.
  - `["copy", rev, row, column, height, width, destRow, destColumn]` copies the entire rectangle at the given top left to an equal-sized destination. Read all source values and blanks as they were immediately before the command. Source and destination may overlap. Source blanks clear corresponding destinations. All dimensions are positive.
- `rollup(edits, revision, windows)` uses the snapshot helper. Return one array of summaries per window in input order. A window is `[rowStart, rowEnd, columnStart, columnEnd]`, with inclusive starts and exclusive ends. Each start is at most its end. Include only rows containing stored cells inside that window. For each such row return `[row, count, sum, minimum, maximum]` over just those cells. Sort by increasing numeric row.

All functions are tested individually and together. Inputs satisfy these contracts. Never mutate input data or retain state between calls. Keep all synchronous exports and edit only the existing `src/*.mjs` modules. Use Node.js 24 built-ins without network or packages. Run `node check.mjs` to reproduce the problem and again after repair. Summarize the cause, changes and checks.
