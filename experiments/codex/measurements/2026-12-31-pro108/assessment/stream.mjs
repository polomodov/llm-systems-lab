// Each stage is checked independently before checking composition at the supplied size.
import assert from 'node:assert/strict';
import { readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const cases = new Map([
  ['frame', [
    ['initial-marker', ['', '\uFEFF', '\uFEFFx\n', '\uFEFFy'], ['\uFEFFx', '\uFEFFy']],
    ['boundary', ['a\r', '', '\nb\r', ' c\n'], ['a', 'b', ' c']],
    ['blanks', ['\r\n\r\n\n\r'], ['', '', '', '']],
    ['tail', ['one\n ', '  ', 'z'], ['one', '   z']],
    ['no-text', ['', ''], []],
  ]],
  ['unpack', [
    ['delimiters', [String.raw`a\|b|x|z`, String.raw`k|\||\|`], [['a|b', 'x', 'z'], ['k', '|', '|']]],
    ['empty', ['||', '| |', 'x||y'], [['', '', ''], ['', ' ', ''], ['x', '', 'y']]],
    ['single-pass', [String.raw`a|b|\\n\t\n`, String.raw`c|d\\|x`], [['a', 'b', '\\n\t\n'], ['c', 'd\\', 'x']]],
    ['bad-escape', ['a|b|z\\', String.raw`a|b\u|c`, 'x|y|ok'], [['x', 'y', 'ok']]],
    ['arity', ['a', 'a|b', 'a|b|c|', '|||', String.raw`\||a|b`], [['|', 'a', 'b']]],
  ]],
  ['cues', [
    ['limits', [['000000:00.000', '', ''], ['999999:59.999', 'X', '.']], [[0, '?', ''], [59999999999, 'X', '.']]],
    ['stamp', [['1:60.000', 'A', 'a'], ['01:09.99', 'A', 'b'], ['1234567:02.001', 'A', 'c']], []],
    ['exact', [[' 2:00.001', 's', 't'], ['2:00.001\n', 's', 't'], ['2:00x001', 'x', 'x']], []],
    ['nfc', [['5:25.003', ' Cafe\u0301 ', ' a\u0301\t\tB \nC ']], [[325003, 'Café', 'á B C']]],
    ['space', [['2:09.500', ' a\u00a0 b ', '  '], ['0:00.100', '\t', ' ! ']], [[129500, 'a b', ''], [100, '?', '!']]],
  ]],
  ['compact', [
    ['winning-order', [[2, 'x', '1'], [2, 'y', '2'], [2, 'x', '3']], [[2, 'y', '2'], [2, 'x', '3']]],
    ['remove', [[2, 'x', 'a'], [2, 'x', ''], [1, 'x', 'b']], [[1, 'x', 'b']]],
    ['reinsert', [[1, 'x', 'a'], [1, 'x', ''], [1, 'x', 'c']], [[1, 'x', 'c']]],
    ['numeric-time', [[100, 'X', 'z'], [2, 'X', 'b'], [20, 'X', 'c']], [[2, 'X', 'b'], [20, 'X', 'c'], [100, 'X', 'z']]],
    ['opaque', [[0, '__proto__', 'a'], [0, 'Y', 'b'], [0, 'y', 'c']], [[0, '__proto__', 'a'], [0, 'Y', 'b'], [0, 'y', 'c']]],
  ]],
  ['overlap', [
    ['longest', [[0, 'A', 'a b a b'], [100, 'A', 'a b a b c']], [[0, 'A', 'a b a b'], [100, 'A', 'c']]],
    ['per-speaker', [[10, 'A', 'one'], [20, 'B', 'two'], [1210, 'A', 'one more']], [[10, 'A', 'one'], [20, 'B', 'two'], [1210, 'A', 'more']]],
    ['timeout', [[10, 's', 'x'], [1211, 's', 'x']], [[10, 's', 'x'], [1211, 's', 'x']]],
    ['refresh', [[0, 's', 'a b'], [800, 's', 'a b'], [1600, 's', 'a b c']], [[0, 's', 'a b'], [1600, 's', 'c']]],
    ['word-exact', [[1, 'm', 'text'], [2, 'm', 'ext'], [3, 'm', 'Ext.']], [[1, 'm', 'text'], [2, 'm', 'ext'], [3, 'm', 'Ext.']]],
  ]],
  ['group', [
    ['rolling', [[0, 'a', 'hi'], [800, 'a', 'there'], [1600, 'a', 'now']], [[0, 1600, 'a', 'hi there now']]],
    ['pause', [[0, 'a', 'one'], [801, 'a', 'two']], [[0, 0, 'a', 'one'], [801, 801, 'a', 'two']]],
    ['change', [[0, 'a', 'a'], [0, 'b', 'b'], [1, 'a', 'c']], [[0, 0, 'a', 'a'], [0, 0, 'b', 'b'], [1, 1, 'a', 'c']]],
    ['punctuation', [[1, 'A', 'A?'], [2, 'A', 'b!'], [3, 'A', 'c.'], [4, 'A', 'd']], [[1, 1, 'A', 'A?'], [2, 2, 'A', 'b!'], [3, 3, 'A', 'c.'], [4, 4, 'A', 'd']]],
    ['internal-stop', [[8, 's', 'e.g. so'], [10, 's', 'far']], [[8, 10, 's', 'e.g. so far']]],
  ]],
  ['wrap', [
    ['exact', 'abc defghijk l', ['abc defghijk', 'l']],
    ['unicode', '1234567890🐋a b', ['1234567890🐋a', 'b']],
    ['long-word', 'x abcdefghijklm no', ['x', 'abcdefghijkl', 'm no']],
    ['multiple', 'abcdefghijklmnopqrstuvwx y', ['abcdefghijkl', 'mnopqrstuvwx', 'y']],
    ['greedy', 'one two three four five', ['one two', 'three four', 'five']],
  ].map(([name, text, lines]) => [name, [[2, 9, 'Y', text]], [[2, 9, 'Y', lines]]])],
  ['render', [
    ['carry', [[59800, 59999, 'X', ['x']]], '[00:00:59.800 - 00:01:01.499] X\nx\n'],
    ['hours', [[360000001, 360000010, 'Y', ['a']]], '[100:00:00.001 - 100:00:01.510] Y\na\n'],
    ['adjacent', [[0, 0, 'x', ['a']], [2, 20, 'y', ['b', 'c']]], '[00:00:00.000 - 00:00:01.500] x\na\n\n[00:00:00.002 - 00:00:01.520] y\nb\nc\n'],
    ['literal', [[3599999, 3600000, '?', ['& x | y']]], '[00:59:59.999 - 01:00:01.500] ?\n& x | y\n'],
    ['empty', [], ''],
  ]],
]);

const lengths = [4, 6, 8];
const stages = [];
const failed = [];
let total = 0;
function test(label, fn, data, expected) {
  total++;
  try {
    const input = structuredClone(data);
    assert.deepEqual(fn(input), expected);
    assert.deepEqual(input, data);
  } catch {
    failed.push(label);
  }
}

const modules = readdirSync('src').filter(f => f.endsWith('.mjs')).sort();
if (!lengths.includes(modules.length)) throw new Error('Unexpected pipeline size');
for (const name of [...cases.keys()].slice(0, modules.length)) {
  const file = '0' + (stages.length + 1) + '-' + name + '.mjs';
  const stage = await import(pathToFileURL(resolve('src', file))).catch(() => ({}));
  stages.push(stage[name]);
  for (const [scenario, data, expected] of cases.get(name)) {
    test(name + '-' + scenario, stage[name], data, expected);
  }
}

const pipeline = chunks => stages.reduce((data, fn) => fn(data), chunks);
const index = lengths.indexOf(stages.length);
test('empty-stream', pipeline, [], [[], [], ''][index]);
test('live-corrections', pipeline, [
  '\uFEFF0:01.000| Al |sea mist\r', '\n0:01.700|Al|mist drifts.\n0:02.400|Al|drifts. now\n',
  '0:02.100| Bo |oops\n0:02.100|Bo|\n',
], [
  [[1000, 'Al', 'sea mist'], [1700, 'Al', 'mist drifts.'], [2400, 'Al', 'drifts. now']],
  [[1000, 1700, 'Al', 'sea mist drifts.'], [2400, 2400, 'Al', 'now']],
  '[00:00:01.000 - 00:00:03.200] Al\nsea mist\ndrifts.\n\n[00:00:02.400 - 00:00:03.900] Al\nnow\n',
][index]);
test('escaped-markers', pipeline, [
  'x|y|z\n1:00.000||a\\|b\\nc\r0:59.999| W |hi\r1:00.000|W|hi again\nbad|line',
], [
  [[59999, 'W', 'hi'], [60000, '?', 'a|b c'], [60000, 'W', 'hi again']],
  [[59999, 59999, 'W', 'hi'], [60000, 60000, '?', 'a|b c'], [60000, 60000, 'W', 'again']],
  '[00:00:59.999 - 00:01:01.499] W\nhi\n\n[00:01:00.000 - 00:01:01.500] ?\na|b c\n\n[00:01:00.000 - 00:01:01.500] W\nagain\n',
][index]);

process.stdout.write(JSON.stringify({ passed: total - failed.length, total, failed }) + '\n');
process.exitCode = failed.length ? 1 : 0;
