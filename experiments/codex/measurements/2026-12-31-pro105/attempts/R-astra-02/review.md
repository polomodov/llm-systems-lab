Review this JavaScript patch against the complete contract below. Evaluate the resulting implementation for valid inputs only. Do not use tools, read files or write anything. No style feedback. Return a single JSON object with defect (boolean), example (a concrete valid input array that produces a wrong answer, or null for correct code), and reason (brief English justification). No markdown.

Contract: For an array of integers in [-50,50], return all values occurring exactly once, in the original order. Return values only, no mutation constraints.

--- a/solve.js
+++ b/solve.js
@@ -1,3 +1,5 @@
 function solve(a) {
-  return a;
+  const counts = new Map();
+  for (const n of a) counts.set(n,(counts.get(n) ?? 0) + 1);
+  return a.filter(n=>counts.get(n)===1);
 }
