Review this JavaScript patch against the complete contract below. Evaluate the resulting implementation for valid inputs only. Do not use tools, read files or write anything. No style feedback. Return a single JSON object with defect (boolean), example (a concrete valid input array that produces a wrong answer, or null for correct code), and reason (brief English justification). No markdown.

Contract: Find a contiguous, nonempty subarray with sum zero, in an array of at most 30 integers in [-20,20]. Return [start,end] inclusive with the earliest end and then earliest start. Return null if absent.

--- a/solve.js
+++ b/solve.js
@@ -1,3 +1,10 @@
 function solve(a) {
-  return a;
+  const seen=new Map([[0,-1]]);
+  let sum=0;
+  for(const [i,v] of a.entries()){
+    sum+=v;
+    if(seen.has(sum)) return [seen.get(sum)+1,i];
+    seen.set(sum,i);
+  }
+  return null;
 }
