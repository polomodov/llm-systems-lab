import assert from 'node:assert/strict';
import { readdirSync } from 'node:fs';

const examples = new Map([
  ['doors', [[2, 5], [1, 3], [5, 9]]],
  ['quote', [['Y', '12'], ['X', '10']]],
  ['route', ['A', 'B', 'A']],
  ['tariff', [2, 4], [[0, '2'], [4, '3']]],
  ['manifest', 'left||right'],
  ['transfer', 'A', 1, [['A', 'B', 1, 3]]],
  ['fill', [['Z', 4, 6]], [[2, 3]]],
  ['reserve', [['X', 3, -4]]],
].map(([name, ...args]) => [name, args]));
const expected = [
  [2, 1, 1],
  ['X', '12'],
  { path: ['A'], loops: 1, removed: ['B'] },
  ['4', '10'],
  ['left', '', 'right'],
  [['A', 1], ['B', 3]],
  [[['Z', 3]]],
  [['X', 4, 4]],
];
for (const filename of readdirSync('src').filter(f => f.endsWith('.mjs')).sort()) {
  const name = filename.slice(3, -4);
  const mod = await import('./src/' + filename);
  const example = examples.get(name);
  assert.deepEqual(mod[name](...example), expected[Number(filename.slice(0, 2)) - 1], name);
}
console.log('Dispatch smoke checks passed.');
