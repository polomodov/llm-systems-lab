import assert from 'node:assert/strict';
import { select } from './src/select.mjs';

const rows = [{ a: 1, b: false }, { a: 2, b: true }, { a: null }, {}];
assert.deepEqual(select('a = 1 OR b = TRUE AND a >= 3', rows), [0]);
assert.deepEqual(select('NOT a IN (2, NULL)', rows), []);
assert.deepEqual(select('a IS MISSING', rows), [3]);
assert.throws(() => select('a = ', []), e => e instanceof SyntaxError && e.offset === 4);
console.log('Public examples passed');
