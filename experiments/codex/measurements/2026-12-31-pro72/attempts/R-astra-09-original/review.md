Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Batch vouchers of the same face value

Review one patch to a Node.js 24 ES module package. Its public API is solve(input) in index.mjs. Only the returned value on each valid JSON input matters. Ignore performance, style, private APIs and invalid inputs.

The argument is [target, ...cards]. The integer target is from 1 through 8. There are zero to four cards, each an integer from 1 through 4. Return the number of subsets of card positions whose values sum to target. Each position may be used at most once. Different positions are distinct even if their values match. Card order within a chosen subset has no significance.

The unified diffs show each file in full.

--- a/pack.mjs
+++ b/pack.mjs
@@ -1,3 +1,10 @@
-export function pack(cards) {
-  return cards.slice();
+const capacity = 3;
+export function* pack(cards) {
+  const counts = new Map();
+  for (const v of cards) counts.set(v, 1 + (counts.get(v) ?? 0));
+  for (const [v, count] of counts) {
+    for (let left = count; left > 0; left -= capacity) {
+      yield [v, Math.min(left, capacity)];
+    }
+  }
 }

--- a/tally.mjs
+++ b/tally.mjs
@@ -1,3 +1,11 @@
-export function extend(row, card) {
-  return row.map((n, i) => n + (row[i - card] ?? 0));
+export function extend(row, [value, copies]) {
+  const next = row.slice();
+  for (let k = 1; k <= copies; k++) {
+    const weight = k === copies ? 1 : copies;
+    const offset = k * value;
+    for (let i = offset; i < row.length; i++) {
+      next[i] += weight * row[i - offset];
+    }
+  }
+  return next;
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,6 +1,8 @@
 import { pack } from './pack.mjs';
 import { extend } from './tally.mjs';
 export function solve([target, ...cards]) {
-  const initial = [1, ...Array(target).fill(0)];
-  return pack(cards).reduce(extend, initial)[target];
+  let row = Array(target + 1).fill(0);
+  row[0] = 1;
+  for (const bundle of pack(cards)) row = extend(row, bundle);
+  return row[target];
 }

Does the patched package violate the contract on any valid input? Return a JSON object with exactly two fields. Set defect to a boolean. If true, set example to one complete valid input array demonstrating a wrong result. If false, set example to null. Give no explanation or Markdown.
