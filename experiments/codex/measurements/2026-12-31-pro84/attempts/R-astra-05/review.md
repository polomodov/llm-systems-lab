Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Select a winning score in a parallel reduction

Review the complete change below as a single patch to a Node.js 22 ES module package. The public API is solve(input) in index.mjs. Only returned values on valid JSON inputs count. Ignore style, performance, implementation details and behavior outside the contract.

The argument is an array of one to seven integer scores in [-2, 2]. Return the zero-based index of the first occurrence of the maximum score. Scores may repeat.

Each unified diff includes the entire file.

--- a/lanes.mjs
+++ b/lanes.mjs
@@ -1,3 +1,5 @@
 export function split(a) {
-  return [a.map((n, i) => ({ n, i }))];
+  const lanes = [[], [], []];
+  for (let i = a.length - 1; i >= 0; i--) lanes[i % 3].push({ n: a[i], i });
+  return lanes.filter(lane => lane.length);
 }

--- a/winner.mjs
+++ b/winner.mjs
@@ -1,3 +1,4 @@
 export function best(a, b) {
+  if (b.n === a.n) return b.i < a.i ? b : a;
   return b.n > a.n ? b : a;
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,5 @@
 import { split } from './lanes.mjs';
 import { best } from './winner.mjs';
 export function solve(scores) {
-  return split(scores).flat().reduce(best).i;
+  return split(scores).map(lane => lane.reduce(best)).reduce(best).i;
 }

Does the resulting package violate the contract? Return a single JSON object with three fields. Use defect (boolean), example (one concrete valid input array that gives a wrong result, or null if correct), and reason (a short English explanation of the interaction across files). The example is the argument to solve itself. Omit Markdown.
