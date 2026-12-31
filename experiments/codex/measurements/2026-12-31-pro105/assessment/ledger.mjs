import assert from 'node:assert/strict';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const failed = [];
let total = 0;
function test(name, run) {
  total++;
  try {
    run();
  } catch {
    failed.push(name);
  }
}

const { reconcile } = await import(pathToFileURL(join(process.argv[2], 'src/ledger.mjs'))).catch(() => ({}));
const pay = (id, amount, fee) => ({ id, kind: 'capture', amount: String(amount), fee: String(fee) });
const refund = (id, target, amount) => ({ id, kind: 'refund', target, amount: String(amount) });
const cap = (id, grossLeft, feeLeft) => ({ id, grossLeft: String(grossLeft), feeLeft: String(feeLeft) });
const ret = (id, feeReturned) => ({ id, feeReturned: String(feeReturned) });
const reject = (index, reason) => ({ index, reason });
function scenario(name, events, captures = [], refunds = [], rejected = [], ignored = []) {
  test(name, () => {
    const input = structuredClone(events);
    assert.deepEqual(reconcile(input), { captures, refunds, rejected, ignored });
    assert.deepEqual(input, events);
  });
}

scenario('empty', []);
scenario('mixed-retry', [
  pay('X', 12, 2), refund('r', 'X', 4),
  { fee: '2', amount: '12', kind: 'capture', id: 'X' },
  { amount: '4', target: 'X', kind: 'refund', id: 'r' }
], [cap('X', 8, 1)], [ret('r', 1)], [], [2, 3]);
scenario('unique-across-kinds', [pay('a', 5, 5), refund('a', 'a', 1), refund('r', 'a', 3), pay('r', 1, 0)],
  [cap('a', 2, 2)], [ret('r', 3)], [reject(1, 'conflict'), reject(3, 'conflict')]);
scenario('strict-precedence', [pay('a', 1, 0), pay('a', '00', 8), refund('x', 'missing', '0'),
  refund('a', 'bad', 'x'), refund('a2', 'z', 100)], [cap('a', 1, 0)], [],
  [reject(1, 'conflict'), reject(2, 'invalid'), reject(3, 'conflict'), reject(4, 'unknown')]);
scenario('future-unreserved', [refund('r', 'p', 1), pay('p', 2, 3), pay('p', 3, 1), refund('r', 'p', 1)],
  [cap('p', 2, 1)], [ret('r', 0)], [reject(0, 'unknown'), reject(1, 'invalid')]);
scenario('no-backfill', [refund('r', 'x', 5), pay('x', 5, 5)], [cap('x', 5, 5)], [], [reject(0, 'unknown')]);
scenario('refund-target-is-refund', [pay('a', 3, 0), refund('b', 'a', 1), refund('c', 'b', 1)],
  [cap('a', 2, 0)], [ret('b', 0)], [reject(2, 'unknown')]);
scenario('correct-excess-and-replay', [pay('a', 9, 2), refund('r', 'a', 8), refund('s', 'a', 2),
  refund('s', 'a', 1), refund('r', 'a', 8), refund('t', 'a', 1)],
  [cap('a', 0, 0)], [ret('r', 2), ret('s', 0)], [reject(2, 'excess'), reject(5, 'excess')], [4]);
scenario('colliding-refund-target', [pay('1', 5, 1), pay('2', 5, 0), refund('r', '1', 4),
  refund('r', '2', 4), refund('r', '1', 3), refund('r', '1', 4)],
  [cap('1', 1, 0), cap('2', 5, 0)], [ret('r', 1)], [reject(3, 'conflict'), reject(4, 'conflict')], [5]);
scenario('opaque-ordered-ids', [pay('8', 11, 0), pay('__proto__', 17, 17), pay('1', 15, 13),
  refund('constructor', '__proto__', 3), pay('a', 1, 0), pay('A', 1, 1)],
  [cap('8', 11, 0), cap('__proto__', 14, 14), cap('1', 15, 13), cap('a', 1, 0), cap('A', 1, 1)],
  [ret('constructor', 3)]);
const bad = ['', ' 2', '2 ', '3\n', '+1', '-2', '1.0', '０', '1e2', '00', '02', '1'.repeat(31)];
scenario('bad-amounts', [...bad, '0'].map((s, i) => pay(String(i), s, 0)), [], [],
  [...bad, '0'].map((_, i) => reject(i, 'invalid')));
scenario('bad-fees', [...bad, '10'].map((s, i) => pay(String(i), 9, s)), [], [],
  [...bad, '10'].map((_, i) => reject(i, 'invalid')));
scenario('bad-refunds', [pay('p', 100, 25), ...bad.map((s, i) => refund(String(i), 'p', s))],
  [cap('p', 100, 25)], [], bad.map((_, i) => reject(i + 1, 'invalid')));
scenario('interleaved', [pay('X', 7, 3), pay('Y', 3, 1), refund('a', 'X', 1), refund('b', 'Y', 1),
  refund('c', 'X', 3), refund('d', 'Y', 1), refund('e', 'X', 3)],
  [cap('X', 0, 0), cap('Y', 1, 0)], [ret('a', 0), ret('b', 0), ret('c', 2), ret('d', 1), ret('e', 1)]);
scenario('ties-to-even', [pay('p', 8, 4), ...Array.from({ length: 8 }, (_, i) => refund(String(i), 'p', 1))],
  [cap('p', 0, 0)], [0, 1, 1, 0, 0, 1, 1, 0].map((n, i) => ret(String(i), n)));
const half = 5n * 10n ** 28n;
scenario('huge-exact-tie', [pay('p', 2n * half, 2n * half - 1n), refund('u', 'p', half)],
  [cap('p', half, half - 1n)], [ret('u', half)]);
scenario('either-side-of-half', [pay('x', 2n * half, 1), pay('y', 2n * half, 1),
  refund('a', 'x', half - 1n), refund('b', 'y', half + 1n)],
  [cap('x', half + 1n, 1), cap('y', half - 1n, 0)], [ret('a', 0), ret('b', 1)]);
scenario('max-digits', [pay('p', '9'.repeat(30), '9'.repeat(30)), refund('r', 'p', '9'.repeat(30))],
  [cap('p', 0, 0)], [ret('r', '9'.repeat(30))]);
scenario('unchanged-input', [pay('x', 7, 1), refund('a', 'x', 4), pay('x', 7, 2), pay('x', 7, 1)],
  [cap('x', 3, 0)], [ret('a', 1)], [reject(2, 'conflict')], [3]);

console.log(JSON.stringify({ passed: total - failed.length, total, failed }));
process.exitCode = failed.length ? 1 : 0;
