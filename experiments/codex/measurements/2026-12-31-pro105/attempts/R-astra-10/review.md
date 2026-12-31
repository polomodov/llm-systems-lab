Review this JavaScript patch against the complete contract below. Evaluate the resulting implementation for valid inputs only. Do not use tools, read files or write anything. No style feedback. Return a single JSON object with defect (boolean), example (a concrete valid input array that produces a wrong answer, or null for correct code), and reason (brief English justification). No markdown.

Contract: Compute the median of 1 to 99 integers each in [-10000000000,10000000000]. Use the exact arithmetic mean of the two center values for even length. Returned number only.

--- a/solve.js
+++ b/solve.js
@@ -1,3 +1,5 @@
 function solve(a) {
-  return a;
+  const b=a.slice().sort((x,y)=>x-y);
+  const k=b.length>>1;
+  return b.length%2 ? b[k] : (b[k-1]+b[k]) >> 1;
 }
