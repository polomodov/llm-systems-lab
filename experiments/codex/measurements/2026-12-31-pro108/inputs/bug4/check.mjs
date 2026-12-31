import assert from 'node:assert/strict';
import { report } from './src/report.mjs';

const expected = [['run', 3], ['stop', 1]];
assert.deepEqual(report([['run', 'run', 'run', 'stop']]), expected);
assert.deepEqual(report([['run', 'run'], ['run', 'stop']]), expected);
