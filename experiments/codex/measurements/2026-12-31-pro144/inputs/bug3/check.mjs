import assert from 'node:assert/strict';
import { rollup } from './src/rollup.mjs';

const edits = [
  ['set', 1, 0, 1, 9],
  ['set', 1, 0, 2, -3],
  ['set', 1, 0, 3, 4],
  ['copy', 2, 0, 0, 1, 2, 0, 2],
];
assert.deepEqual(rollup(edits, 2, [[0, 1, 0, 4]]), [[[0, 2, 18, 9, 9]]]);
