import assert from 'node:assert/strict';
import { readPages } from './src/pages.mjs';
import { normalize } from './src/normalize.mjs';
import { settle } from './src/settle.mjs';
import { toCsv } from './src/export.mjs';

const row = { payment_id: '001', rev: 1, merchant: ' Ink, Inc. ', iso: 'USD', minor: '12', state: 'posted' };
const pages = new Map([
  [null, { entries: [row, { ...row, payment_id: '1', minor: '-4' }], cursor: '' }],
  ['', { entries: [], cursor: 'end' }],
  ['end', { entries: [{ ...row, rev: 2, minor: '14' }], cursor: null }],
]);
const calls = [];
const records = await readPages(async cursor => {
  calls.push(cursor);
  if (calls.length > 3) throw new Error('Unexpected extra request');
  return pages.get(cursor);
});
assert.deepEqual(calls, [null, '', 'end']);
assert.equal(toCsv(settle(records.map(normalize))),
  'account,currency,count,total\r\n"Ink, Inc.",USD,2,10\r\n');
console.log('Settlement export smoke passed');
