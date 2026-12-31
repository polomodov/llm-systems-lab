Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Reuse a typed scratch buffer for camera shake detection

Review one patch to a Node.js 24 ES module package. Its public API is solve(input) in index.mjs. Only the returned value on each valid JSON input matters. Ignore performance, style, private APIs and invalid inputs.

The argument is an array of exactly four integers, each from 0 through 6. For each adjacent pair compute the square of their difference. Return true if the sum of the three squares is at least 75, and false otherwise.

The unified diffs show each file in full.

--- a/features.mjs
+++ b/features.mjs
@@ -1,3 +1,8 @@
-export function features(points) {
-  return points.slice(1).map((value, i) => (value - points[i]) ** 2);
+export function features(points, scale) {
+  const buffer = new Uint8ClampedArray(points.length - 1);
+  for (let i = 0; i < buffer.length; i++) {
+    const delta = points[i + 1] - points[i];
+    buffer[i] = scale * delta * delta;
+  }
+  return buffer;
 }

--- a/detect.mjs
+++ b/detect.mjs
@@ -1,3 +1,4 @@
 export function detect(samples, threshold) {
-  return samples.reduce((a, b) => a + b, 0) >= threshold;
+  for (let i = 1; i < samples.length; i++) samples[i] += samples[i - 1];
+  return samples.at(-1) >= threshold;
 }

--- a/index.mjs
+++ b/index.mjs
@@ -1,5 +1,6 @@
 import { features } from './features.mjs';
 import { detect } from './detect.mjs';
 export function solve(input) {
-  return detect(features(input), 75);
+  const scale = 3;
+  return detect(features(input, scale), 75 * scale);
 }

Does the patched package violate the contract on any valid input? Return a JSON object with exactly two fields. Set defect to a boolean. If true, set example to one complete valid input array demonstrating a wrong result. If false, set example to null. Give no explanation or Markdown.
