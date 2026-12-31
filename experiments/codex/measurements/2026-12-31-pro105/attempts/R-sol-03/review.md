Review this JavaScript patch against the complete contract below. Evaluate the resulting implementation for valid inputs only. Do not use tools, read files or write anything. No style feedback. Return a single JSON object with defect (boolean), example (a concrete valid input array that produces a wrong answer, or null for correct code), and reason (brief English justification). No markdown.

Contract: Return the earliest zero-based index of a maximum-sum window of exactly three consecutive values in an integer array (length 3 to 20, entries -50 to 50).

--- a/solve.js
+++ b/solve.js
@@ -1,3 +1,8 @@
 function solve(a) {
-  return a;
+  let sum = a[0]+a[1]+a[2], top = sum, i = 0;
+  for (let j=3;j<a.length;j++) {
+    sum += a[j]-a[j-3];
+    if (top <= sum) { top=sum; i=j-2; }
+  }
+  return i;
 }
