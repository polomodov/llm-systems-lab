import assert from 'node:assert/strict';
import { excerpt } from './src/excerpt.mjs';

const runs = [['ink', 'A🦊'], ['air', ''], ['ink', 'B'], ['chalk', 'CD']];
assert.deepEqual(excerpt(runs, 0, 1), [['ink', 'A']]);
assert.deepEqual(excerpt(runs, 1, 4), [['ink', '🦊B'], ['chalk', 'C']]);
