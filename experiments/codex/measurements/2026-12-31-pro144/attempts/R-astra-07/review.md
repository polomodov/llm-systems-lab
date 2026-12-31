Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Compose two poster edits into one index map

Review one patch to a Node.js 24 ES module package. Its public API is solve(input) in index.mjs. Only the returned value on each valid JSON input matters. Ignore performance, style, private APIs and invalid inputs.

The argument is [a, p, b, q]. The integers a and b range from 0 through 4. The integers p and q are each 0 or 1. Start with the row [0,1,2,3,4]. First rotate it a positions to the left, wrapping around, then reverse the result if p is 1. Apply the same rule with b and q to that new row. Return the final row as an array.

The unified diffs show each file in full.

--- a/edit.mjs
+++ b/edit.mjs
@@ -1,3 +1,3 @@
 export function edit(shift, flip) {
-  return { shift, flip };
+  return { origin: (shift + 4 * flip) % 5, step: 1 - 2 * flip };
 }

--- a/view.mjs
+++ b/view.mjs
@@ -1,4 +1,7 @@
-export function apply(row, op) {
-  const shifted = row.slice(op.shift).concat(row.slice(0, op.shift));
-  return op.flip ? shifted.reverse() : shifted;
+export function through(first, second) {
+  const origin = second.origin + second.step * first.origin;
+  return { origin: (origin + 5) % 5, step: first.step * second.step };
 }
+export function at(view, i) {
+  return (view.origin + i * view.step + 5) % 5;
+}

--- a/index.mjs
+++ b/index.mjs
@@ -1,6 +1,6 @@
 import { edit } from './edit.mjs';
-import { apply } from './view.mjs';
+import { through, at } from './view.mjs';
 export function solve([a, p, b, q]) {
-  const row = [0, 1, 2, 3, 4];
-  return apply(apply(row, edit(a, p)), edit(b, q));
+  const view = through(edit(a, p), edit(b, q));
+  return Array.from({ length: 5 }, (_, i) => at(view, i));
 }

Does the patched package violate the contract on any valid input? Return a JSON object with exactly two fields. Set defect to a boolean. If true, set example to one complete valid input array demonstrating a wrong result. If false, set example to null. Give no explanation or Markdown.
