import assert from 'node:assert/strict';
import { browse } from './src/browse.mjs';

const feeds = [
  [['A', 1, 8], ['C', 3, 9]],
  [['B', 2, 8]],
];
const first = browse(feeds, 3, 1, null);
assert.deepEqual(first, { items: [['A', 1, 8]], cursor: [3, 8, 'A'] });
assert.deepEqual(browse(feeds, 5, 2, first.cursor), {
  items: [['B', 2, 8], ['C', 3, 9]],
  cursor: null,
});
