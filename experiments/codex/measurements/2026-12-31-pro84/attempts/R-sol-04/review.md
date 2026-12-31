Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Batch events at the same position in a coverage sweep

Review the complete change below as a single patch to a Node.js 22 ES module package. The public API is solve(input) in index.mjs. Only returned values on valid JSON inputs count. Ignore style, performance, implementation details and behavior outside the contract.

The argument is an array of zero to three closed integer intervals [a,b] with 0 <= a <= b <= 6. Return the number of distinct integer points covered by at least one interval. Repetition, nesting, overlap and arbitrary input order are allowed.

Each unified diff includes the entire file.

--- a/events.mjs
+++ b/events.mjs
@@ -1,3 +1,8 @@
 export function build(ranges) {
-  return ranges.flatMap(([a, b]) => [[a, 1], [b, -1]]);
+  const delta = new Map();
+  for (const [a, b] of ranges) {
+    delta.set(a, (delta.get(a) ?? 0) + 1);
+    delta.set(b + 1, (delta.get(b + 1) ?? 0) - 1);
+  }
+  return [...delta].filter(([, n]) => n !== 0);
 }

--- a/sweep.mjs
+++ b/sweep.mjs
@@ -1,9 +1,9 @@
 export function count(events) {
-  let depth = 0, start = 0, total = 0;
+  let depth = 0, last = 0, total = 0;
   for (const [x, n] of events) {
-    if (depth === 0) start = x;
+    if (depth > 0) total += x - last;
     depth += n;
-    if (depth === 0) total += x - start + 1;
+    last = x;
   }
   return total;
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,5 @@
 import { build } from './events.mjs';
 import { count } from './sweep.mjs';
 export function solve(input) {
-  return count(build(input).sort((a, b) => a[0] - b[0] || b[1] - a[1]));
+  return count(build(input).sort((a, b) => a[0] - b[0]));
 }

Does the resulting package violate the contract? Return a single JSON object with three fields. Use defect (boolean), example (one concrete valid input array that gives a wrong result, or null if correct), and reason (a short English explanation of the interaction across files). The example is the argument to solve itself. Omit Markdown.
