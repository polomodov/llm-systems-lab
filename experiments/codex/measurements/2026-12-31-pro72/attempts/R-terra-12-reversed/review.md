Use only this prompt, no files, tools, external resources or delegation. Return a single JSON value without markdown. Use English.

Replace two undo stacks with a single editable history

Review one patch to a Node.js 24 ES module package. Its public API is solve(input) in index.mjs. Only the returned value on each valid JSON input matters. Ignore performance, style, private APIs and invalid inputs.

The argument is an array of zero to five integer commands. Each is -2, -1, 0, 1 or 2. Start at color 0. Commands 0, 1 and 2 set the color. Only an actual color change creates a new history entry and discards any redo entries. Painting the current color has no effect. Command -1 undoes one change, and -2 redoes one change. Ignore unavailable undo or redo operations. Return the final visible color.

The unified diffs show each file in full.

--- a/index.mjs
+++ b/index.mjs
@@ -1,10 +1,11 @@
 import { move } from './cursor.mjs';
 import { paint } from './paint.mjs';
 export function solve(actions) {
-  const state = { current: 0, back: [], forward: [] };
+  const state = { frames: [0], cursor: 0 };
   for (const code of actions) {
-    if (code < 0) move(state, code === -1 ? -1 : 1);
+    if (code === -2) move(state, 1);
+    else if (code === -1) move(state, -1);
     else paint(state, code);
   }
-  return state.current;
+  return state.frames[state.cursor];
 }

--- a/paint.mjs
+++ b/paint.mjs
@@ -1,6 +1,8 @@
 export function paint(state, color) {
-  if (state.current === color) return;
-  state.back.push(state.current);
-  state.current = color;
-  state.forward = [];
+  const frames = state.frames;
+  const end = state.cursor + 1;
+  if (frames[end - 1] === color) return;
+  frames.length = end;
+  frames.push(color);
+  state.cursor = end;
 }

--- a/cursor.mjs
+++ b/cursor.mjs
@@ -1,8 +1,4 @@
 export function move(state, direction) {
-  const from = direction < 0 ? state.back : state.forward;
-  const into = direction < 0 ? state.forward : state.back;
-  if (from.length) {
-    into.push(state.current);
-    state.current = from.pop();
-  }
+  const next = state.cursor + direction;
+  if (next >= 0 && next < state.frames.length) state.cursor = next;
 }

Does the patched package violate the contract on any valid input? Return a JSON object with exactly two fields. Set defect to a boolean. If true, set example to one complete valid input array demonstrating a wrong result. If false, set example to null. Give no explanation or Markdown.
