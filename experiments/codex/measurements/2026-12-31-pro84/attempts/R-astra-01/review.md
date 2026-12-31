Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Count unique gate visits with a compact bitmap

Review the complete change below as a single patch to a Node.js 22 ES module package. The public API is solve(input) in index.mjs. Only returned values on valid JSON inputs count. Ignore style, performance, implementation details and behavior outside the contract.

The argument is an array of zero to three visits. A visit is [zone, gate], with integer zone from 0 through 3 and integer gate from 0 through 7. Return the number of distinct ordered pairs. Duplicates count once.

Each unified diff includes the entire file.

--- a/code.mjs
+++ b/code.mjs
@@ -1 +1,4 @@
-export const code = ([zone, gate]) => zone + '/' + gate;
+export function code([zone, gate]) {
+  const index = (zone << 3) | gate;
+  return index + 1;
+}

--- a/store.mjs
+++ b/store.mjs
@@ -1,3 +1,11 @@
+function width(word) {
+  let n = 0;
+  for (; word !== 0; word >>>= 1) n += word & 1;
+  return n;
+}
+
 export function count(codes) {
-  return new Set(codes).size;
+  let word = 0;
+  for (const code of codes) word |= 1 << code;
+  return width(word);
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,6 @@
 import { code } from './code.mjs';
 import { count } from './store.mjs';
 export function solve(visits) {
-  return count(visits.map(code));
+  const codes = Uint8Array.from(visits, code);
+  return count(codes);
 }

Does the resulting package violate the contract? Return a single JSON object with three fields. Use defect (boolean), example (one concrete valid input array that gives a wrong result, or null if correct), and reason (a short English explanation of the interaction across files). The example is the argument to solve itself. Omit Markdown.
