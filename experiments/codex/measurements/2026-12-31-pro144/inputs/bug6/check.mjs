import assert from 'node:assert/strict';
import { simulate } from './src/simulate.mjs';

const stock = [['a', 'lime', 5, 2], ['b', 'lime', 7, 3]];
const ship = [2, 'ship', 'order', 'lime', 4];
assert.deepEqual(simulate(stock, [ship]).log, [['order', 0]]);
assert.deepEqual(simulate(stock, [ship, [3, 'return', 'order', 1]]), {
  stock: [['a', 'lime', 5, 0], ['b', 'lime', 7, 2]],
  log: [['order', 0], ['order', 0]],
  outstanding: [['order', [['a', 2], ['b', 1]]]],
});
