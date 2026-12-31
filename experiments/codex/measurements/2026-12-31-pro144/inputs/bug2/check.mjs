import assert from 'node:assert/strict';
import { rebuild } from './src/rebuild.mjs';

const nodes = ['page', 'card', 'theme', 'source', 'test'];
const edges = [
  ['page', 'card'], ['card', 'theme'], ['theme', 'card'],
  ['card', 'source'], ['test', 'source'],
];

assert.deepEqual(rebuild(nodes, edges, ['source'], []),
  [['source'], ['card', 'theme'], ['page'], ['test']]);
