// Independent contract checks for copies of the two public teaching exercises.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , episode, cwd] = process.argv;
const max = Number.MAX_SAFE_INTEGER;
const cases = [];
const test = (name, run) => cases.push([name, run]);
const load = file => import(pathToFileURL(join(cwd, 'src', file)));

function stockChecks(checkout, reserve) {
  const line = (sku, quantity = 1) => ({ sku, quantity });
  const reject = (name, lines, fn = checkout) => test(name, () => {
    const stock = { pen: 7, pad: max, spare: 4 };
    const before = structuredClone(stock);
    assert.throws(() => fn(lines, stock));
    assert.deepEqual(stock, before);
  });

  test('empty-order', () => {
    const stock = { pen: 3 };
    assert.deepEqual(checkout([], stock), { items: [] });
    assert.deepEqual(stock, { pen: 3 });
  });
  test('trim-merge-preserve-first-order', () => {
    const stock = { '9': 5, '2': 2, spare: 1 };
    const lines = [line(' 9\t'), line('2', 2), line('9', 3), line(' 9')];
    assert.deepEqual(checkout(lines, stock), { items: [line('9', 5), line('2', 2)] });
    assert.deepEqual(stock, { '9': 0, '2': 0, spare: 1 });
  });
  test('safe-boundary', () => {
    const stock = { pad: max };
    assert.deepEqual(checkout([line('pad', max - 1), line(' pad ')], stock), { items: [line('pad', max)] });
    assert.deepEqual(stock, { pad: 0 });
  });
  reject('combined-overflow', [line('pen'), line('pad', max), line(' pad ')]);
  reject('non-array', line('pen'));
  reject('blank-sku', [line('pen'), line('  \t')]);
  reject('non-string-sku', [line('pen'), line(1)]);
  reject('negative-quantity', [line('pen'), line('pen', -1)]);
  reject('fractional-quantity', [line('pen'), line('pad', 1.5)]);
  reject('string-quantity', [line('pen'), line('pad', '2')]);
  reject('unknown-after-valid', [line('pen'), line('missing')]);
  reject('reserve-unknown-after-valid', [line('pad'), line('pen'), line('missing')], reserve);
}

function migrationChecks(loadInvoices, buildReport) {
  const record = (invoice_id, amount_minor) => ({ invoice_id, amount_minor, currency: 'RUB' });
  const item = (id, amountMinor) => ({ id, amountMinor, currency: 'RUB' });
  const report = rows => buildReport(async () => rows, async () => {
    throw new Error('The injected loader does not need a page');
  });
  test('empty-first-page-and-ordered-ids', async () => {
    const pages = [
      { records: [], next_cursor: 'second' },
      { records: [record('002', 0), record('0001', 57)], next_cursor: 'end' },
      { records: [record('003', max)], next_cursor: null },
    ];
    const calls = [];
    const rows = await loadInvoices(async cursor => {
      calls.push(cursor);
      return pages.shift();
    });
    assert.deepEqual(calls, [null, 'second', 'end']);
    assert.deepEqual(rows, [item('002', 0), item('0001', 57), item('003', max)]);
  });
  test('cursor-self-cycle', async () => {
    const calls = [];
    await assert.rejects(async () => loadInvoices(async cursor => {
      calls.push(cursor);
      if (calls.length > 2) throw new Error('Repeated page');
      return { records: [], next_cursor: 'again' };
    }));
    assert.deepEqual(calls, [null, 'again']);
  });
  for (const [name, change] of [
    ['numeric-id', { invoice_id: 4 }],
    ['negative-amount', { amount_minor: -1 }],
    ['fractional-amount', { amount_minor: 2.5 }],
    ['string-amount', { amount_minor: '23' }],
    ['unsafe-amount', { amount_minor: max + 1 }],
    ['unknown-currency', { currency: 'USD' }],
  ]) {
    test(name, async () => {
      const records = [record('001', 3), { ...record('002', 23), ...change }];
      await assert.rejects(async () => loadInvoices(async () => ({ records, next_cursor: null })));
    });
  }
  test('empty-report', async () => {
    assert.deepEqual(await report([]), { invoiceIds: [], count: 0, totalMinor: 0, currency: 'RUB' });
  });
  test('exact-safe-total', async () => {
    assert.deepEqual(await report([item('002', max - 1), item('01', 1)]), {
      invoiceIds: ['002', '01'], count: 2, totalMinor: max, currency: 'RUB',
    });
  });
  test('reject-unsafe-total', () => assert.rejects(async () => report([item('01', max), item('02', 1)])));
  test('cli-one-json-line', () => {
    const text = execFileSync(process.execPath, ['src/main.mjs'], {
      cwd, encoding: 'utf8', timeout: 5000, stdio: ['ignore', 'pipe', 'pipe'],
    }).replace(/\r?\n$/, '');
    assert.doesNotMatch(text, /[\r\n]/);
    assert.deepEqual(JSON.parse(text), { invoiceIds: ['0007', '0100'], count: 2, totalMinor: 1500, currency: 'RUB' });
  });
}

try {
  if (episode === 'multi-file-bug') {
    const { checkout } = await load('checkout.mjs');
    const { reserve } = await load('inventory.mjs');
    assert.equal(typeof checkout, 'function');
    assert.equal(typeof reserve, 'function');
    stockChecks(checkout, reserve);
  } else if (episode === 'interface-migration') {
    const { loadInvoices } = await load('api.mjs');
    const { buildReport } = await load('report.mjs');
    assert.equal(typeof loadInvoices, 'function');
    assert.equal(typeof buildReport, 'function');
    migrationChecks(loadInvoices, buildReport);
  } else throw new Error('Unknown episode');
} catch (error) {
  test('load-public-exports', () => { throw error; });
}

const failed = [];
for (const [name, run] of cases) {
  try { await run(); } catch { failed.push(name); }
}
console.log(JSON.stringify({ passed: cases.length - failed.length, total: cases.length, failed }));
process.exitCode = failed.length ? 1 : 0;
