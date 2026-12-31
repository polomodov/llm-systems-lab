import assert from 'node:assert/strict';
import { openings } from './src/openings.mjs';

const bookings = [
  ['book', 'S', 0, 9, 3],
  ['cancel', 'S', 2, 4],
  ['book', 'T', 5, 7, 1],
];

assert.deepEqual(openings(bookings, 0, 10, 5, 2, 4), [[0, 5, 2]]);
