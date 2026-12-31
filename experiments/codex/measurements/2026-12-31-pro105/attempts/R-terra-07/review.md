Review this JavaScript patch against the complete contract below. Evaluate the resulting implementation for valid inputs only. Do not use tools, read files or write anything. No style feedback. Return a single JSON object with defect (boolean), example (a concrete valid input array that produces a wrong answer, or null for correct code), and reason (brief English justification). No markdown.

Contract: Return the length of a longest strictly increasing subsequence in the given array of 0 to 30 integers in [-20,20]. Elements need not be adjacent.

--- a/solve.js
+++ b/solve.js
@@ -1,3 +1,12 @@
 function solve(a) {
-  return a;
+  const ends=[];
+  for (const x of a) {
+    let lo=0, hi=ends.length;
+    while(lo<hi) {
+      const m=(lo+hi)>>1;
+      if(ends[m]<x) lo=m+1; else hi=m;
+    }
+    ends[lo]=x;
+  }
+  return ends.length;
 }
