Review this JavaScript patch against the complete contract below. Evaluate the resulting implementation for valid inputs only. Do not use tools, read files or write anything. No style feedback. Return a single JSON object with defect (boolean), example (a concrete valid input array that produces a wrong answer, or null for correct code), and reason (brief English justification). No markdown.

Contract: Each reservation [s,e] occupies one room on [s,e), where 0 <= s < e <= 100. For up to 20 reservations return the minimum number of rooms required. Empty input gives zero.

--- a/solve.js
+++ b/solve.js
@@ -1,3 +1,7 @@
 function solve(a) {
-  return a;
+  const events=a.flatMap(([s,e])=>[[s,1],[e,-1]]);
+  events.sort((x,y)=>x[0]-y[0] || y[1]-x[1]);
+  let current=0, peak=0;
+  for (const [,delta] of events) peak=Math.max(peak,current+=delta);
+  return peak;
 }
