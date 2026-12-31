import assert from 'node:assert/strict';
import { itinerary } from './src/itinerary.mjs';

assert.deepEqual(itinerary([2, 1430, 0], [[20, 0]]), [[3, 10]]);
assert.deepEqual(itinerary([0, 30, 120], [[10, 0], [150, 60]]), [[-1, 1360], [0, 130]]);
