Review this JavaScript patch against the complete contract below. Evaluate the resulting implementation for valid inputs only. Do not use tools, read files or write anything. No style feedback. Return a single JSON object with defect (boolean), example (a concrete valid input array that produces a wrong answer, or null for correct code), and reason (brief English justification). No markdown.

Contract: Input is a nonempty array of up to 20 positive integers at most 100. Split 100 cents proportionally using integer floor shares, then allocate remaining pennies one each by largest remainder first, ties in original index order. Return the shares in original order.

--- a/solve.js
+++ b/solve.js
@@ -1,3 +1,8 @@
 function solve(a) {
-  return a;
+  const sum=a.reduce((x,y)=>x+y,0);
+  const cents=a.map(x=>Math.floor(x*100/sum));
+  const order=a.map((x,i)=>({i,r:x*100%sum})).sort((x,y)=>y.r-x.r || x.i-y.i);
+  const left=100-cents.reduce((x,y)=>x+y,0);
+  for (let j=0;j<left;j++) cents[order[j].i]++;
+  return cents;
 }
