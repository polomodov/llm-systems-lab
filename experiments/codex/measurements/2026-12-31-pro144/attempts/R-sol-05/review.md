Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Count key gestures incrementally in fixed-size blocks

Review one patch to a Node.js 24 ES module package. Its public API is solve(input) in index.mjs. Only the returned value on each valid JSON input matters. Ignore performance, style, private APIs and invalid inputs.

The argument is an array of zero to seven integer codes, each 0, 1 or 2. Discard all zeros, then count contiguous occurrences of the sequence [2,1,2]. Count every starting position, including overlapping occurrences. Return the count.

The unified diffs show each file in full.

--- a/blocks.mjs
+++ b/blocks.mjs
@@ -1,3 +1,3 @@
-export function blocks(codes) {
-  return [codes.filter(x => x !== 0)];
+export function* blocks(codes) {
+  for (let i = 0; i < codes.length; i += 4) yield codes.slice(i, i + 4);
 }

--- a/detector.mjs
+++ b/detector.mjs
@@ -1,7 +1,10 @@
-export function scan(block) {
-  let hits = 0;
-  for (let i = 2; i < block.length; i++) {
-    if (block[i-2] === 2 && block[i-1] === 1 && block[i] === 2) hits++;
+const next = [[0, 1], [2, 1], [0, 3], [2, 1]];
+export function scan(block, carry) {
+  let state = carry, hits = 0;
+  for (const code of block) {
+    if (code === 0) continue;
+    state = next[state][code - 1];
+    if (state === 3) hits++;
   }
-  return hits;
+  return { state, hits };
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,11 @@
 import { blocks } from './blocks.mjs';
 import { scan } from './detector.mjs';
 export function solve(codes) {
-  return scan(blocks(codes)[0]);
+  let carry = 0, total = 0;
+  for (const block of blocks(codes)) {
+    const { state, hits } = scan(block, carry);
+    total += hits;
+    carry = state === 3 ? 1 : state;
+  }
+  return total;
 }

Does the patched package violate the contract on any valid input? Return a JSON object with exactly two fields. Set defect to a boolean. If true, set example to one complete valid input array demonstrating a wrong result. If false, set example to null. Give no explanation or Markdown.
