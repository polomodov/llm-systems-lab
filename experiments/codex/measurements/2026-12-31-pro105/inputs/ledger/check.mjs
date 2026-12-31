import assert from 'node:assert/strict';
import { reconcile } from './src/ledger.mjs';

const capture = { id: 'p', kind: 'capture', amount: '4', fee: '2' };
const refund = id => ({ id, kind: 'refund', target: 'p', amount: '1' });
assert.deepEqual(reconcile([capture, refund('r1'), refund('r2'), refund('r1'), refund('r3')]), {
  captures: [{ id: 'p', grossLeft: '1', feeLeft: '0' }],
  refunds: [{ id: 'r1', feeReturned: '0' }, { id: 'r2', feeReturned: '1' }, { id: 'r3', feeReturned: '1' }],
  rejected: [],
  ignored: [3]
});
console.log('Public example passed');
