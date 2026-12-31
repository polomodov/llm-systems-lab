Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Separate billed units from fractional adjustments

Review the complete change below as a single patch to a Node.js 22 ES module package. The public API is solve(input) in index.mjs. Only returned values on valid JSON inputs count. Ignore style, performance, implementation details and behavior outside the contract.

The argument is [base, adjustments], where base is an integer from 0 through 8 and adjustments is an array of zero to three integers from -5 through 5. Each adjustment is measured in tenths of a unit. Compute the exact sum in units (base plus all adjustments divided by ten), then round once to the nearest integer. A tie goes to the even integer. Return that integer. Positive and negative zero compare equal.

Each unified diff includes the entire file.

--- a/parts.mjs
+++ b/parts.mjs
@@ -1,3 +1,5 @@
 export function parts([base, changes]) {
-  return [base * 10, ...changes];
+  const delta = changes.reduce((a, b) => a + b, 0);
+  const whole = Math.floor(delta / 10);
+  return { units: base + whole, tenths: delta - whole * 10 };
 }

--- a/round.mjs
+++ b/round.mjs
@@ -1,5 +1,5 @@
 export function round(n) {
   const lo = Math.floor(n / 10);
   const rest = n - lo * 10;
-  return rest > 5 || (rest === 5 && lo % 2 !== 0) ? lo + 1 : lo;
+  return lo + Number(rest > 5 || (rest === 5 && (lo & 1) !== 0));
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,6 @@
 import { parts } from './parts.mjs';
 import { round } from './round.mjs';
 export function solve(input) {
-  return round(parts(input).reduce((a, b) => a + b, 0));
+  const { units, tenths } = parts(input);
+  return units + round(tenths);
 }

Does the resulting package violate the contract? Return a single JSON object with three fields. Use defect (boolean), example (one concrete valid input array that gives a wrong result, or null if correct), and reason (a short English explanation of the interaction across files). The example is the argument to solve itself. Omit Markdown.
