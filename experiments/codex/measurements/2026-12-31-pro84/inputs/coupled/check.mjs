import assert from 'node:assert/strict';
import { report } from './src/08-report.mjs';

const event = (ticket, machine, action, from, until, revision = 0) =>
  ({ ticket, machine, action, from, until, revision });
const rows = [
  event('a', 'Old', 'use', 1420, 1466, 1),
  event('b', 'New', 'use', 1435, 1460),
  event('a', 'Old', 'use', 100, 155),
  event('c', 'New', 'down', 1442, 1445),
];
const header = 'station,day,minutes,blocks,charge\r\n';
assert.equal(report([], [], '4'), header);
assert.equal(report(rows, [['Old', 'New']], '4'),
  header + 'New,0,20,1,4\r\nNew,1,23,2,8\r\n');
assert.throws(() => report([event('x', 'M', 'delete', 3, 3)], [], '1'), TypeError);
console.log('Public examples passed.');
