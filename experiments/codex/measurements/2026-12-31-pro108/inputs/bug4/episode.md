# Repair the batched status report

A device emits one nonempty, case-sensitive status string per sample. The analytics service reports the longest consecutive run of each status. Changing the batch size sometimes changes the answer. Repair summary construction and merging so any partition of the same stream gives the same result.

The public functions are synchronous and tested independently.

- `inspect(batch)` summarizes an array of statuses. Return exactly `{ size, head, tail, peaks }`. Size counts samples. Head and tail are each `[status, length]` for the initial and final consecutive runs respectively. They may have different lengths even for the same status. For an empty batch both are null. Peaks is an array of `[status, maxRunLength]` pairs, one per distinct status, sorted by status in ascending JavaScript string order. An empty batch has no peaks.
- `combine(left, right)` receives any two valid summaries. Return the summary of their concatenation in order, using only those summaries. Runs can cross a boundary. Combining with an empty batch on either side preserves the result. Repeated merges can be grouped arbitrarily, and a merged summary can be used as either input.
- `report(batches)` takes an array of batches and returns just the peaks for the whole stream. Keep using the two helpers. An empty batch between samples does not break a run.

All lengths and sums are safe integers. Leave inputs unchanged and do not retain state between calls. Edit only the existing modules in `src/`, using Node.js 22+ built-ins with no packages or network. Run `node check.mjs` to reproduce, fix the defect and rerun the check. Summarize your diagnosis and verification.
