Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Merge order updates from two independent workers

Review the complete change below as a single patch to a Node.js 22 ES module package. The public API is solve(input) in index.mjs. Only returned values on valid JSON inputs count. Ignore style, performance, implementation details and behavior outside the contract.

The argument is an array of zero to four updates. Each update is [id, revision, value]. id is "A" or "B". revision is an integer from 1 through 3. value is null, 0 or 1. Each (id, revision) pair occurs at most once. For each id retain its highest revision, even if an older update arrived later. A retained null removes that id. Return the number of surviving ids.

Each unified diff includes the entire file.

--- a/latest.mjs
+++ b/latest.mjs
@@ -1,7 +1,7 @@
 export function reduce(rows) {
   const best = new Map();
   for (const row of rows) {
     if (!best.has(row[0]) || best.get(row[0])[1] < row[1]) best.set(row[0], row);
   }
-  return [...best.values()];
+  return [...best.values()].filter(row => row[2] !== null);
 }

--- a/workers.mjs
+++ b/workers.mjs
@@ -1,3 +1,5 @@
 export function dispatch(rows, worker) {
-  return worker(rows);
+  const lanes = [[], []];
+  for (const [i, row] of rows.entries()) lanes[i % 2].push(row);
+  return lanes.flatMap(lane => worker(lane));
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,6 @@
 import { reduce } from './latest.mjs';
 import { dispatch } from './workers.mjs';
 export function solve(rows) {
-  return dispatch(rows, reduce).filter(row => row[2] !== null).length;
+  const candidates = dispatch(rows, reduce);
+  return reduce(candidates).length;
 }

Does the resulting package violate the contract? Return a single JSON object with three fields. Use defect (boolean), example (one concrete valid input array that gives a wrong result, or null if correct), and reason (a short English explanation of the interaction across files). The example is the argument to solve itself. Omit Markdown.
