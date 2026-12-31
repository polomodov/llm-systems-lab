import assert from 'node:assert/strict';
import { plan } from './src/plan.mjs';

assert.deepEqual(plan([], []), { reward: 0, finish: 0, slots: [] });
const jobs = [
  { id: 'box', ready: 0, length: 1, due: 7, reward: 9, needs: ['cut'] },
  { id: 'cut', ready: 0, length: 2, due: 3, reward: 1, needs: [] },
  { id: 'rush', ready: 0, length: 2, due: 2, reward: 8, needs: [] }
];
assert.deepEqual(plan(jobs, [[2, 5]]), {
  reward: 10, finish: 6,
  slots: [{ id: 'cut', start: 0, end: 2 }, { id: 'box', start: 5, end: 6 }]
});
console.log('Public examples passed');
