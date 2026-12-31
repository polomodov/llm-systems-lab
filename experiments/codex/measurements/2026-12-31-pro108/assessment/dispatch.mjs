// Each case scores the public return value or exception, input preservation and repeatability.
import assert from 'node:assert/strict';
import { readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const cases = new Map([
  ['doors', [
    ['empty', [[]], []],
    ['unsorted', [[[6, 7], [2, 5], [1, 7], [3, 6]]], [2, 2, 1, 3]],
    ['equal-start', [[[1, 4], [1, 2], [1, 2], [2, 3]]], [3, 1, 2, 1]],
    ['smallest-free', [[[0, 5], [1, 3], [5, 8], [2, 7]]], [1, 2, 1, 3]],
    ['touching', [[[-3, 0], [2, 3], [0, 2]]], [1, 1, 1]],
  ]],
  ['quote', [
    ['withdrawn', [[['a', '10'], ['b', null], ['a', null]]], null],
    ['last-wins', [[['a', '1'], ['b', '10'], ['a', '20'], ['c', '15']]], ['b', '15']],
    ['same-cost', [[['2', '003'], ['10', '3'], ['X', '12']]], ['10', '3']],
    ['single', [[['__proto__', null], ['__proto__', '000']]], ['__proto__', '0']],
    ['exact', [[['B', '90071992547409920'], ['A', '90071992547409921']]], ['B', '90071992547409921']],
  ]],
  ['route', [
    ['empty', [[]], { path: [], loops: 0, removed: [] }],
    ['consecutive', [['Z', 'Z', 'Z']], { path: ['Z'], loops: 2, removed: [] }],
    ['return', [['A', 'B', 'C', 'A', 'B']], { path: ['A', 'B'], loops: 1, removed: ['C', 'B'] }],
    ['nested', [['A', 'B', 'C', 'B', 'D', 'A']], { path: ['A'], loops: 2, removed: ['C', 'D', 'B'] }],
    ['opaque', [['01', '1', 'constructor', '1']], { path: ['01', '1'], loops: 1, removed: ['constructor'] }],
  ]],
  ['tariff', [
    ['zero', [[0, 0], [[0, '004']]], ['0', '0']],
    ['boundary', [[1, 1, 1, 0, 3], [[2, '7'], [0, '4']]], ['4', '4', '7', '0', '21']],
    ['crossings', [[9, 2], [[4, '5'], [7, '9'], [0, '2']]], ['41', '18']],
    ['duplicate', [[5], [[0, '7'], [2, '8'], [0, '2'], [2, '0']]], ['4']],
    ['exact', [[1000000000000], [[0, '9007199254740993']]], ['9007199254740993000000000000']],
  ]],
  ['manifest', [
    ['empty', [''], ['']],
    ['edges', ['|  |X||'], ['', '  ', 'X', '', '']],
    ['escapes', [String.raw`a\|b|\\|\n|\\n`], ['a|b', '\\', '\n', String.raw`\n`]],
    ['utf16', ['\u{1f69a}|x\\X\n'], { offset: 4 }],
    ['dangling', ['a\\'], { offset: 1 }],
  ]],
  ['transfer', [
    ['no-service', ['B', 5, []], [['B', 5]]],
    ['chain', ['Z', 1, [['B', 'C', 4, 6], ['Z', 'B', 1, 4]]], [['B', 4], ['C', 6], ['Z', 1]]],
    ['too-late', ['A', 5, [['A', 'B', 4, 8], ['B', 'C', 9, 11]]], [['A', 5]]],
    ['overtaking', ['A', 0, [['A', 'B', 0, 12], ['A', 'B', 4, 7], ['B', 'C', 8, 9]]],
      [['A', 0], ['B', 7], ['C', 9]]],
    ['cycle', ['2', 0, [['2', '10', 1, 9], ['10', '2', 9, 13]]], [['10', 9], ['2', 0]]],
  ]],
  ['fill', [
    ['empty', [[], [[0, 0], [0, 1]]], [[], null]],
    ['expiry', [[['B', 2, 1], ['A', 3, 2]], [[1, 3], [2, 1]]], [[['A', 3]], null]],
    ['ordered', [[['Z', 2, 4], ['B', 5, 8], ['A', 2, 8]], [[1, 5]]], [[['Z', 2], ['A', 2], ['B', 1]]]],
    ['rollback', [[['Q', 2, 9], ['R', 1, 8]], [[1, 4], [1, 3]]], [null, [['R', 1], ['Q', 2]]]],
    ['partial', [[['W', 3, 3]], [[1, 1], [1, 0], [2, 1], [3, 1]]], [[['W', 1]], [], [['W', 1]], null]],
  ]],
  ['reserve', [
    ['empty', [[]], []],
    ['same-time', [[['A', 1, -8], ['A', 1, 8]]], [['A', 0, 0]]],
    ['peak-first', [[['b', 3, 2], ['b', 2, -9], ['b', 1, 7]]], [['b', 2, 9]]],
    ['initial', [[['2', 0, -5], ['10', 2, 6], ['2', 2, -4]]], [['10', 0, 6], ['2', 9, 9]]],
    ['peak-last', [[['constructor', 1, -7], ['constructor', 2, 18]]], [['constructor', 7, 18]]],
  ]],
]);

function checkCall(fn, args, expected) {
  const original = structuredClone(args);
  if (Array.isArray(expected) || expected === null || !Object.hasOwn(expected, 'offset')) {
    assert.deepEqual(fn(...args), expected);
  } else {
    assert.throws(() => fn(...args), e => e instanceof SyntaxError && e.offset === expected.offset);
  }
  assert.deepEqual(args, original);
}

const selected = readdirSync('src').filter(file => file.endsWith('.mjs')).sort();
assert.ok([4, 6, 8].includes(selected.length));
const failed = [];
let total = 0;
for (const [i, [name, checks]] of [...cases].slice(0, selected.length).entries()) {
  const filename = '0' + (i + 1) + '-' + name + '.mjs';
  assert.equal(selected[i], filename);
  const mod = await import(pathToFileURL(resolve('src', filename))).catch(() => ({}));
  for (const [label, args, expected] of checks) {
    if (typeof label !== 'string') throw new TypeError('Expected a string case label');
    total++;
    try {
      assert.deepEqual(Object.keys(mod), [name]);
      checkCall(mod[name], args, expected);
      checkCall(mod[name], args, expected);
    } catch {
      failed.push(`${name}/${label}`);
    }
  }
}
console.log(JSON.stringify({ passed: total - failed.length, total, failed }));
process.exitCode = failed.length ? 1 : 0;
