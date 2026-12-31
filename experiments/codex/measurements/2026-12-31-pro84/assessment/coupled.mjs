// Check each stage against fixed expected values before exercising the complete report.
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

function freeze(value) {
  if (value && typeof value === 'object') {
    for (const child of Object.values(value)) freeze(child);
    Object.freeze(value);
  }
  return value;
}

async function load(filename, name) {
  const url = pathToFileURL(resolve('src', filename));
  const mod = await import(url).catch(() => ({}));
  return mod[name];
}

const parse = await load('01-parse.mjs', 'parse');
const latest = await load('02-latest.mjs', 'latest');
const canonical = await load('03-aliases.mjs', 'canonical');
const merge = await load('04-merge.mjs', 'merge');
const subtract = await load('05-subtract.mjs', 'subtract');
const days = await load('06-days.mjs', 'days');
const bill = await load('07-bill.mjs', 'bill');
const report = await load('08-report.mjs', 'report');
const failed = [];
let total = 0;
function check(name, fn, args, expected) {
  total++;
  try {
    assert.equal(typeof fn, 'function');
    freeze(args);
    if (expected === TypeError || expected === Error) {
      assert.throws(() => fn(...args), expected);
    } else {
      assert.deepEqual(fn(...args), expected);
    }
  } catch {
    failed.push(name);
  }
}

const raw = (ticket, machine, from, until, action = 'use', revision = 0) =>
  ({ ticket, revision, machine, from, until, action });
const span = (station, start, end) => ({ station, start, end });
const use = (...times) => ({ ...span(...times), kind: 'use' });
const down = (...times) => ({ ...span(...times), kind: 'down' });
const part = (station, day, start, end) => ({ station, day, start, end });
const event = (id, rev, period) => ({ id, rev, ...period });
const line = (station, day, minutes, blocks, charge) => ({ station, day, minutes, blocks, charge });

const base = raw('007', ' A,B \n', 0, 1000000, 'down', 12);
check('parse-trim', parse, [{ ...base, extra: true }], event('007', 12, down('A,B', 0, 1000000)));
check('parse-deletion', parse, [raw('  ', ' M ', 999999, 1000000, 'delete')],
  event('  ', 0, { ...span('M', 999999, 1000000), kind: 'delete' }));
check('parse-object', parse, [null], TypeError);
check('parse-array', parse, [Object.assign([], base)], TypeError);
const malformed = {
  ticket: [7, ''], machine: [false, '\n\t '], action: ['USE', 'void'],
  revision: [-1, '12', 1.5, Number.MAX_SAFE_INTEGER + 1],
  from: [-1, '0', 0.5], until: [1000001, 0, 10.5],
};
for (const [key, values] of Object.entries(malformed)) {
  for (const [index, value] of values.entries()) {
    check('parse-' + key + '-' + index, parse, [{ ...base, [key]: value }], TypeError);
  }
}
check('parse-invalid-delete', parse, [raw('a', 'b', 7, 6, 'delete')], TypeError);

const first = event('2', 2, use('X', 1, 8));
const newer = event('2', 10, down('Y', 3, 4));
const gone = { ...newer, rev: 11, kind: 'delete' };
const other = event('10', 0, use('X', 1, 8));
check('latest-numeric-revision', latest, [[newer, first]], [newer]);
check('latest-sort-id', latest, [[first, other]], [other, first]);
check('latest-winner-deleted', latest, [[gone, other, first, newer]], [other]);
check('latest-resurrect', latest, [[gone, { ...first, rev: 12 }]], [{ ...first, rev: 12 }]);
check('latest-order-insensitive', latest, [[first, { ...use('X', 1, 8), rev: 2, id: '2' }]], [first]);
check('latest-conflict', latest, [[first, { ...first, kind: 'down' }]], Error);
check('latest-superseded-conflict', latest, [[newer, first, { ...first, end: 7 }]], Error);

check('alias-chain', canonical, [[first, newer], [['X', 'Z'], ['Z', 'M'], ['X', 'Z']]],
  [{ ...first, station: 'M' }, newer]);
check('alias-special', canonical, [[first], [['X', '__proto__'], ['__proto__', 'constructor']]],
  [{ ...first, station: 'constructor' }]);
check('alias-conflict', canonical, [[], [['A', 'B'], ['A', 'C']]], Error);
check('alias-cycle', canonical, [[first], [['A', 'B'], ['B', 'C'], ['C', 'A']]], Error);
check('alias-self', canonical, [[first], [['X', 'X']]], Error);

const source = (...periods) => periods.map((period, i) => event(String(i), 0, period));
check('merge-bridge', merge, [source(use('X', 6, 12), use('X', 1, 3), use('X', 3, 6))],
  [use('X', 1, 12)]);
check('merge-nested', merge, [source(down('X', 1, 20), down('X', 2, 4), down('X', 18, 25))],
  [down('X', 1, 25)]);
check('merge-independent-keys', merge,
  [source(use('a', 1, 4), use('Z', 8, 9), use('Z', 2, 4), down('Z', 3, 6))],
  [down('Z', 3, 6), use('Z', 2, 4), use('Z', 8, 9), use('a', 1, 4)]);
check('subtract-many', subtract,
  [[down('X', 0, 3), down('X', 5, 8), down('X', 12, 17), use('X', 1, 15)]],
  [span('X', 3, 5), span('X', 8, 12)]);
check('subtract-spanning', subtract,
  [[down('X', 2, 12), use('X', 0, 3), use('X', 5, 7), use('X', 8, 16)]],
  [span('X', 0, 2), span('X', 12, 16)]);
check('subtract-boundaries', subtract, [[down('X', 0, 1), down('X', 7, 9), use('X', 1, 7)]],
  [span('X', 1, 7)]);
check('subtract-isolation', subtract, [[down('X', 0, 10), use('Y', 1, 7)]], [span('Y', 1, 7)]);
check('subtract-full', subtract, [[down('X', 0, 10), use('X', 0, 10)]], []);

check('days-exact', days, [[span('X', 1440, 2880)]], [part('X', 1, 0, 1440)]);
check('days-multiple', days, [[span('X', 1438, 4323)]],
  [part('X', 0, 1438, 1440), part('X', 1, 0, 1440), part('X', 2, 0, 1440), part('X', 3, 0, 3)]);
check('days-order', days, [[span('X', 2880, 2881), span('Y', 1, 9)]],
  [part('X', 2, 0, 1), part('Y', 0, 1, 9)]);

check('bill-small', bill, [[part('A', 0, 1, 6)], '9000'], [line('A', 0, 5, 0, '0')]);
check('bill-grace-once', bill, [[part('A', 4, 5, 9), part('A', 4, 0, 4)], '3'],
  [line('A', 4, 8, 1, '3')]);
check('bill-round-once', bill, [[part('A', 1, 30, 40), part('A', 1, 1, 11)], '5'],
  [line('A', 1, 20, 1, '5')]);
check('bill-exact', bill, [[part('A', 0, 0, 21)], '9007199254740993'],
  [line('A', 0, 21, 2, '18014398509481986')]);
check('bill-sort', bill, [[part('a', 0, 0, 6), part('Z', 10, 0, 35), part('Z', 2, 0, 36)], '0'],
  [line('Z', 2, 36, 3, '0'), line('Z', 10, 35, 2, '0'), line('a', 0, 6, 1, '0')]);

const header = 'station,day,minutes,blocks,charge\r\n';
check('report-empty', report, [[], [], '0'], header);
check('report-deleted', report, [[raw('x', 'M', 0, 20, 'delete', 1), raw('x', 'A', 0, 3)], [], '4'], header);
check('report-quote', report, [[raw('x', ' A,"Q" ', 0, 36), raw('y', 'R\nS', 1, 5)], [], '5'],
  header + '"A,""Q""",0,36,3,15\r\n"R\nS",0,4,0,0\r\n');
check('report-correction-chain', report, [[raw('x', ' M ', 1410, 1460, 'use', 10),
  raw('x', 'Z', 3000, 3333, 'use', 9), raw('y', 'K', 1455, 1470), raw('z', 'J', 1430, 1445, 'down')],
  [['M', 'J'], ['J', 'K']], '9007199254740993'],
  header + 'K,0,20,1,9007199254740993\r\nK,1,25,2,18014398509481986\r\n');
check('report-split-then-round', report,
  [[raw('a', 'X', 0, 24), raw('b', 'Y', 4, 8, 'down')], [['Y', 'X']], '9'],
  header + 'X,0,20,1,9\r\n');
check('report-superseded-bad', report, [[raw('a', 'X', 1, 1), raw('a', 'X', 1, 4, 'use', 2)], [], '3'], TypeError);
check('report-bad-aliases', report, [[], [['b', 'b']], '3'], Error);
check('report-conflict-before-alias', report,
  [[raw('x', 'Old', 1, 6), raw('x', 'New', 1, 6)], [['Old', 'New']], '3'], Error);

console.log(JSON.stringify({ passed: total - failed.length, total, failed }));
process.exitCode = failed.length ? 1 : 0;
