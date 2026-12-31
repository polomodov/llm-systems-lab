import assert from 'node:assert/strict';
import { publish } from './src/publish.mjs';

const base = [['theme', 'night'], ['count', 12]];
assert.deepEqual(publish(base, [[['put', 'theme', 'day']]]), [['count', 12], ['theme', 'day']]);
assert.deepEqual(publish(base, [[['mask', 'theme'], ['put', 'count', 0]]]), [['count', 0]]);
