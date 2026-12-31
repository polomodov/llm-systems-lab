// Offline contract checks for the independent depot modules.
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const failed = [];
let total = 0;

async function exercise(name, cases) {
  const url = pathToFileURL(resolve('src', name + '.mjs'));
  const library = await import(url).catch(() => ({}));
  for (const [scenario, input, expected] of cases) {
    total++;
    try {
      assert.deepEqual(Object.keys(library), [name]);
      const original = structuredClone(input);
      if (expected === RangeError) {
        assert.throws(() => library[name](...input), RangeError);
      } else {
        const result = library[name](...input);
        assert.deepEqual(result, expected);
        const second = library[name](...input);
        assert.notEqual(second, result);
        assert.deepEqual(second, expected);
      }
      assert.deepEqual(input, original);
    } catch {
      failed.push(name + '/' + scenario);
    }
  }
}

await exercise('alerts', [
  ['idle', [[], -1, 1], []],
  ['thresholds', [[[1, 'a', 6], [2, 'a', 7], [3, 'a', 8], [4, 'a', 5], [5, 'a', 3],
    [6, 'a', 7]], 3, 7], [['a', 2, 5], ['a', 6, null]]],
  ['last-reading', [[[0, 'a', 9], [0, 'a', 5], [1, 'a', 7], [2, 'a', 0],
    [2, 'a', 6]], 2, 7], [['a', 1, null]]],
  ['interleave', [[[9, 'z', 0], [2, 'A', 0], [1, 'z', 8], [1, 'A', 7], [3, 'A', 8]],
    0, 7], [['A', 1, 2], ['z', 1, 9], ['A', 3, null]]],
  ['special-id', [[[0, '__proto__', -2], [0, '0', -1], [3, '0', -7]], -7, -2],
    [['0', 0, 3], ['__proto__', 0, null]]],
]);

await exercise('bins', [
  ['empty', [[], 5], { loads: [], rejected: [] }],
  ['descending', [[['a', 2], ['d', 5], ['c', 3], ['b', 5]], 10],
    { loads: [{ ids: ['b', 'd'], free: 0 }, { ids: ['c', 'a'], free: 5 }], rejected: [] }],
  ['best-fit', [[['a', 8], ['b', 6], ['c', 3], ['d', 1]], 10],
    { loads: [{ ids: ['a'], free: 2 }, { ids: ['b', 'c', 'd'], free: 0 }], rejected: [] }],
  ['earliest-tie', [[['a', 6], ['b', 6], ['c', 3], ['d', 1]], 10],
    { loads: [{ ids: ['a', 'c', 'd'], free: 0 }, { ids: ['b'], free: 4 }], rejected: [] }],
  ['reject', [[['z', 6], ['__proto__', 5], ['A', 6], ['X', 12]], 5],
    { loads: [{ ids: ['__proto__'], free: 0 }], rejected: ['X', 'A', 'z'] }],
]);

await exercise('costs', [
  ['zero', [[], []], { totals: [], unpriced: [] }],
  ['effective-time', [[['C', 10, '7'], ['C', 3, '2'], ['C', 3, '4']],
    [['C', 10, 5], ['C', 2, 7], ['C', 3, 1], ['C', 9, 2]]],
    { totals: [['C', 3, '47']], unpriced: [1] }],
  ['exact', [[['z', 1, '-9007199254740993'], ['z', 2, '2']], [['z', 2, 1], ['z', 1, 3]]],
    { totals: [['z', 2, '-27021597764222977']], unpriced: [] }],
  ['zero-units', [[['a', 0, '-10']], [['z', 0, 0], ['a', 1, 0], ['Z', 2, 3]]],
    { totals: [['a', 1, '0']], unpriced: [0, 2] }],
  ['order', [[['z', 0, '5'], ['A', 1, '3'], ['z', 1, '-5'], ['__proto__', 0, '0']],
    [['z', 0, 3], ['__proto__', 0, 2], ['z', 1, 3], ['A', 1, 1]]],
    { totals: [['A', 1, '3'], ['__proto__', 1, '0'], ['z', 2, '0']], unpriced: [] }],
]);

await exercise('deliveries', [
  ['empty', [[], [[3, 5]], 2], []],
  ['cross-touch', [[[6, 8], [0, 3], [3, 7], [1, 2]], [], 5], [[0, 3]]],
  ['split', [[[0, 21]], [[14, 18], [3, 5], [4, 7], [7, 8]], 3], [[0, 0], [8, 11], [18, 18]]],
  ['overhang', [[[4, 7], [10, 12], [14, 20]], [[0, 4], [5, 15], [20, 30]], 2], [[15, 18]]],
  ['sparse', [[[0, 1000000000000]], [[100, 999999999999]], 1],
    [[0, 99], [999999999999, 999999999999]]],
]);

await exercise('events', [
  ['empty', [[]], { active: [], deleted: [], conflicts: [] }],
  ['stale-conflict', [[['B', 3, 'a'], ['B', 10, 'b'], ['B', 3, null], ['B', 10, 'b']]],
    { active: [['B', 10, 'b']], deleted: [], conflicts: [] }],
  ['current-conflict', [[['B', 1, 'x'], ['A', 2, 'y'], ['A', 2, null],
    ['B', 1, 'z'], ['B', 1, 'x']]], { active: [], deleted: [], conflicts: ['A', 'B'] }],
  ['restore', [[['x', 1, null], ['x', 2, ''], ['y', 3, null], ['y', 3, null], ['y', 1, 'a']]],
    { active: [['x', 2, '']], deleted: ['y'], conflicts: [] }],
  ['opaque', [[['a', 0, 'x'], ['__proto__', 1, 'y'], ['2', 1, null], ['10', 1, null]]],
    { active: [['__proto__', 1, 'y'], ['a', 0, 'x']], deleted: ['10', '2'], conflicts: [] }],
]);

await exercise('freight', [
  ['empty', ['0', []], []],
  ['zero-denominator', ['-1', [['b', '0']]], RangeError],
  ['remainder', ['2', [['b', '1'], ['c', '1'], ['a', '1'], ['d', '0']]],
    [['b', '1'], ['c', '0'], ['a', '1'], ['d', '0']]],
  ['refund', ['-8', [['x', '1'], ['a', '2'], ['z', '0']]], [['x', '-3'], ['a', '-5'], ['z', '0']]],
  ['large', ['900719925474099300000000000001',
    [['A', '9007199254740992'], ['Z', '9007199254740993']]],
    [['A', '450359962737049625000000000000'], ['Z', '450359962737049675000000000001']]],
]);

await exercise('gates', [
  ['complete', [[['X', ['Y']]], ['X']], { waves: [], blocked: [] }],
  ['waves', [[['z', ['x']], ['x', ['b', 'a', 'a']], ['b', []], ['a', []]], []],
    { waves: [['a', 'b'], ['x'], ['z']], blocked: [] }],
  ['external', [[['a', ['gone']], ['e', ['a', 'ok']], ['ok', ['N']]], ['ok', 'gone']],
    { waves: [['a'], ['e']], blocked: [] }],
  ['unreachable', [[['z', ['a']], ['a', ['b']], ['b', ['a']], ['k', ['none']], ['x', []]], []],
    { waves: [['x']], blocked: ['a', 'b', 'k', 'z'] }],
  ['self', [[['__proto__', ['__proto__']], ['z', []], ['A', []]], []],
    { waves: [['A', 'z']], blocked: ['__proto__'] }],
]);

await exercise('holds', [
  ['empty', [8, []], { live: [], rejected: [], free: 8 }],
  ['equal-time', [6, [[1, 'B', 4, 2], [1, 'A', 3, 1], [1, 'A', 2, 3]]],
    { live: [['A', 2, 4], ['B', 4, 3]], rejected: [1], free: 0 }],
  ['failed-replace', [5, [[0, 'a', 3, 2], [0, 'b', 2, 3], [1, 'a', 4, 9], [2, 'c', 3, 1]]],
    { live: [['b', 2, 3], ['c', 3, 3]], rejected: [2], free: 0 }],
  ['replace', [9, [[0, 'x', 7, 5], [1, 'x', 8, 8], [5, 'y', 2, 2]]],
    { live: [['x', 8, 9]], rejected: [2], free: 1 }],
  ['cancel', [4, [[1, 'b', 2, 9], [1, 'c', 2, 9], [2, 'b', 0, 7], [3, 'c', 6, 0],
    [3, 'c', 5, 3], [4, 'a', 4, 2]]], { live: [['a', 4, 6]], rejected: [4], free: 0 }],
]);

console.log(JSON.stringify({ passed: total - failed.length, total, failed }));
process.exitCode = failed.length ? 1 : 0;
