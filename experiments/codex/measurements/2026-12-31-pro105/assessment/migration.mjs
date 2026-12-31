// Independent v2 settlement cases. Keep the evaluator outside solver copies.
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = process.argv[2];
const cases = [];
const test = (name, fn) => cases.push([name, fn]);
const load = async (file, key) => {
  try {
    const url = pathToFileURL(resolve(root, 'src', file + '.mjs'));
    return (await import(url))[key];
  } catch {
    return undefined;
  }
};
const readPages = await load('pages', 'readPages');
const normalize = await load('normalize', 'normalize');
const settle = await load('settle', 'settle');
const toCsv = await load('export', 'toCsv');

const raw = Object.freeze({
  payment_id: '007', rev: 0, merchant: '  River \n Co  ', iso: 'USD',
  minor: '-90071992547409930000003', state: 'posted',
});
const entry = Object.freeze({
  id: '007', revision: 0, account: 'River \n Co', currency: 'USD',
  amount: '-90071992547409930000003', voided: false,
});
const freeze = rows => Object.freeze(rows.map(row => Object.freeze(row)));
const header = 'account,currency,count,total\r\n';

function fixture(sequence) {
  const calls = [];
  const fetchPage = async token => {
    calls.push(token);
    if (calls.length > sequence.length) throw new Error('Too many requests');
    return sequence[calls.length - 1];
  };
  return { calls, fetchPage };
}

test('pages-opaque', async () => {
  const api = fixture([
    { entries: Object.freeze([null, raw]), cursor: '' },
    { entries: [], cursor: ' 0 ' },
    { entries: [raw, ''], cursor: null },
  ]);
  assert.deepEqual(await readPages(api.fetchPage), [null, raw, raw, '']);
  assert.deepEqual(api.calls, [null, '', ' 0 ']);
});
test('pages-empty-end', async () => {
  const api = fixture([{ entries: [], cursor: null }]);
  assert.deepEqual(await readPages(api.fetchPage), []);
  assert.deepEqual(api.calls, [null]);
});
test('pages-cycle', async () => {
  const api = fixture(['a', 'b', 'a'].map(cursor => ({ entries: [], cursor })));
  await assert.rejects(async () => readPages(api.fetchPage));
  assert.deepEqual(api.calls, [null, 'a', 'b']);
});
test('pages-invalid', async () => {
  for (const bad of [null, { entries: [] }, { entries: false, cursor: null },
    { entries: [], cursor: 0 }, { entries: [], cursor: false }, []]) {
    const api = fixture([bad]);
    await assert.rejects(async () => readPages(api.fetchPage));
    assert.deepEqual(api.calls, [null]);
  }
});
test('pages-error-identity', async () => {
  const err = new Error('service unavailable');
  const calls = [];
  await assert.rejects(async () => readPages(async token => {
    calls.push(token);
    if (token === null && calls.length === 1) return { entries: [], cursor: 'z' };
    if (calls.length > 2) throw new Error('Unexpected retry');
    throw err;
  }), error => error === err);
  assert.deepEqual(calls, [null, 'z']);
});

test('normalize-fields', () => {
  assert.deepEqual(normalize(raw), entry);
  assert.deepEqual(normalize({ ...raw, iso: 'JPY', state: 'void', extra: 'drop', minor: '0' }),
    { ...entry, currency: 'JPY', voided: true, amount: '0' });
});
test('normalize-shape', () => {
  assert.equal(typeof normalize, 'function');
  for (const bad of [null, undefined, [], Object.assign([], raw), true, {}, '']) {
    assert.throws(() => normalize(bad), TypeError);
  }
});
function invalid(name, fields) {
  test(name, () => {
    assert.equal(typeof normalize, 'function');
    for (const [field, values] of Object.entries(fields)) {
      for (const value of values) {
        assert.throws(() => normalize({ ...raw, [field]: value }), TypeError);
      }
    }
  });
}
invalid('normalize-id-revision', {
  payment_id: [7, '1 ', '１', '1\n', '', '3e5'],
  rev: ['2', -1, 1.5, Number.MAX_SAFE_INTEGER + 1, Number.NaN],
});
invalid('normalize-account-state-currency', {
  merchant: [0, ' \t ', null], iso: ['usd', 'USD ', 'CAD', null], state: ['voided', true, null],
});
test('normalize-money', () => {
  assert.deepEqual(normalize({ ...raw, minor: '7', iso: 'EUR', rev: Number.MAX_SAFE_INTEGER }),
    { ...entry, amount: '7', currency: 'EUR', revision: Number.MAX_SAFE_INTEGER });
  for (const minor of ['-0', '00', '01', '-01', '1\n', '1.00', '1e9', ' 0', '+3', '', 7, null]) {
    assert.throws(() => normalize({ ...raw, state: 'void', minor }), TypeError);
  }
});

test('settle-revision', () => {
  const newer = { ...entry, revision: 10, currency: 'JPY', account: 'Q', amount: '81' };
  const copy = Object.fromEntries(Object.entries(newer).reverse());
  assert.deepEqual(settle(freeze([newer, entry, copy, { ...entry, revision: 9 }])),
    [{ account: 'Q', currency: 'JPY', count: 1, total: '81' }]);
});
test('settle-void', () => {
  assert.deepEqual(settle([]), []);
  assert.deepEqual(settle(freeze([{ ...entry, revision: 4, voided: true }, entry])), []);
  assert.deepEqual(settle(freeze([{ ...entry, voided: true }, { ...entry, revision: 1 }])),
    [{ account: entry.account, currency: 'USD', count: 1, total: entry.amount }]);
});
test('settle-conflict', () => {
  assert.equal(typeof settle, 'function');
  for (const change of [{ account: 'B' }, { currency: 'JPY' }, { voided: true }, { amount: '0' }]) {
    const other = { ...entry, ...change };
    const latest = { ...entry, revision: 10 };
    assert.throws(() => settle([entry, other]), Error);
    assert.throws(() => settle([latest, entry, other]), Error);
  }
});
test('settle-precision-and-zero', () => {
  const items = freeze([entry, { ...entry, id: '7', amount: '1' },
    { ...entry, account: 'A', id: '01', amount: '-4' },
    { ...entry, account: 'A', id: '1', amount: '4' }]);
  assert.deepEqual(settle(items), [
    { account: 'A', currency: 'USD', count: 2, total: '0' },
    { account: entry.account, currency: 'USD', count: 2, total: '-90071992547409930000002' },
  ]);
});
test('settle-sort-and-group', () => {
  const expected = [['Z', 'EUR'], ['Z', 'USD'], ['__proto__', 'JPY'], ['z', 'USD'], ['é', 'JPY']];
  const rows = expected.map(([account, currency], index) =>
    ({ ...entry, account, currency, id: String(index), amount: '7' })).reverse();
  assert.deepEqual(settle(freeze(rows)), expected.map(([account, currency]) =>
    ({ account, currency, count: 1, total: '7' })));
});

const group = Object.freeze({ account: 'X', currency: 'EUR', count: 1, total: '0' });
test('csv-empty', () => assert.equal(toCsv([]), header));
test('csv-order-and-scale', () => {
  assert.equal(toCsv(freeze([group, { ...group, account: '001', total: entry.amount }])),
    header + 'X,EUR,1,0\r\n001,EUR,1,-90071992547409930000003\r\n');
});
test('csv-punctuation', () => {
  assert.equal(toCsv(freeze([{ ...group, account: 'B,"Q"' }, { ...group, account: 'R "S' }])),
    header + '"B,""Q""",EUR,1,0\r\n"R ""S",EUR,1,0\r\n');
});
test('csv-newlines', () => {
  assert.equal(toCsv(freeze(['A\rB', 'C\nD', 'E\r\nF'].map(account => ({ ...group, account })))),
    header + '"A\rB",EUR,1,0\r\n"C\nD",EUR,1,0\r\n"E\r\nF",EUR,1,0\r\n');
});
test('end-to-end', async () => {
  const api = fixture([
    { entries: [raw, { ...raw, payment_id: '8' }], cursor: '0' },
    { entries: [{ ...raw, payment_id: '8', rev: 1, state: 'void' },
      { ...raw, payment_id: '7', minor: '2' }], cursor: null },
  ]);
  const items = (await readPages(api.fetchPage)).map(normalize);
  assert.equal(toCsv(settle(items)), header + '"River \n Co",USD,2,-90071992547409930000001\r\n');
  assert.deepEqual(api.calls, [null, '0']);
});

const failed = [];
for (const [name, check] of cases) {
  try { await check(); } catch { failed.push(name); }
}
console.log(JSON.stringify({ passed: cases.length - failed.length, total: cases.length, failed }));
process.exitCode = failed.length ? 1 : 0;
