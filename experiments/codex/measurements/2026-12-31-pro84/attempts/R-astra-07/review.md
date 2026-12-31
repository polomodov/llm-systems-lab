Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Serve a weighted percentile from a sparse index

Review the complete change below as a single patch to a Node.js 22 ES module package. The public API is solve(input) in index.mjs. Only returned values on valid JSON inputs count. Ignore style, performance, implementation details and behavior outside the contract.

The argument is [weights, rank], where weights contains one to five integers in [0, 3] with positive sum and rank is a one-based integer from 1 through that sum. Expand each index i into weights[i] copies of i in ascending index order. Return the value at the requested one-based rank in the expanded list.

Each unified diff includes the entire file.

--- a/indexer.mjs
+++ b/indexer.mjs
@@ -1,4 +1,9 @@
 export function build(weights) {
+  const rows = [];
   let n = 0;
-  return weights.map((w, i) => ({ i, end: n += w }));
+  for (const [i, w] of weights.entries()) {
+    n += w;
+    if (w) rows.push({ i, end: n });
+  }
+  return rows;
 }

--- a/locate.mjs
+++ b/locate.mjs
@@ -1,3 +1,9 @@
 export function locate(rows, rank) {
-  return rows.find(row => row.end >= rank).i;
+  let lo = 0, hi = rows.length - 1;
+  while (lo < hi) {
+    const m = (lo + hi) >>> 1;
+    if (rows[m].end < rank) lo = m + 1;
+    else hi = m;
+  }
+  return lo;
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,6 @@
 import { build } from './indexer.mjs';
 import { locate } from './locate.mjs';
 export function solve([weights, rank]) {
-  return locate(build(weights), rank);
+  const rows = build(weights);
+  return locate(rows, rank);
 }

Does the resulting package violate the contract? Return a single JSON object with three fields. Use defect (boolean), example (one concrete valid input array that gives a wrong result, or null if correct), and reason (a short English explanation of the interaction across files). The example is the argument to solve itself. Omit Markdown.
