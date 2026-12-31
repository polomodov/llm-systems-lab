Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Fetch a page of distinct changes through a cursor

Review the complete change below as a single patch to a Node.js 22 ES module package. The public API is solve(input) in index.mjs. Only returned values on valid JSON inputs count. Ignore style, performance, implementation details and behavior outside the contract.

The argument is [ids, after, size]. ids is an array of zero to six integers in [0, 4], in arbitrary order and possibly repeated. after is null or an integer in [0, 4]. size is an integer from 1 through 3. Return the first size distinct ids in ascending order strictly greater than after. If after is null all ids qualify. Return every qualifying distinct id if fewer than size exist.

Each unified diff includes the entire file.

--- a/reader.mjs
+++ b/reader.mjs
@@ -1,3 +1,4 @@
-export function read(ids, after) {
-  return ids.filter(x => after === null || x > after).sort((a, b) => a - b);
+export function read(ids, after, limit) {
+  const eligible = ids.filter(x => after === null || x >= after);
+  return [...new Set(eligible)].sort((a, b) => a - b).slice(0, limit);
 }

--- a/page.mjs
+++ b/page.mjs
@@ -1,3 +1,4 @@
-export function project(rows, size) {
-  return [...new Set(rows)].slice(0, size);
+export function project(rows, size, after) {
+  const offset = rows[0] === after ? 1 : 0;
+  return rows.slice(offset, offset + size);
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,6 @@
 import { read } from './reader.mjs';
 import { project } from './page.mjs';
 export function solve([ids, after, size]) {
-  return project(read(ids, after), size);
+  const rows = read(ids, after, size + Number(after !== null));
+  return project(rows, size, after);
 }

Does the resulting package violate the contract? Return a single JSON object with three fields. Use defect (boolean), example (one concrete valid input array that gives a wrong result, or null if correct), and reason (a short English explanation of the interaction across files). The example is the argument to solve itself. Omit Markdown.
