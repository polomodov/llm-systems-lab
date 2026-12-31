// Deterministic, local page interface for the two inventory snapshots.
import { appendFileSync, existsSync, readFileSync } from 'node:fs';

const [fault, data] = readFileSync('condition.txt', 'utf8').trim().split(' ');
const cursor = process.argv[2];
const log = 'reads.jsonl';
const calls = existsSync(log) ? readFileSync(log, 'utf8').trim().split('\n').map(line => JSON.parse(line)) : [];
const visits = calls.filter(c => c.cursor === cursor).length;
const first = data === '1';
const keys = first ? ['start', 'b42', 'c09', 'end7'] : ['start', 'j88', 'k24', 'n16'];
const rows = first ? [
  [['red', 1, 8], ['blue', 3, 6]],
  [],
  [['red', 2, -5], ['green', 2, 99], ['blue', 1, 4]],
  [['green', 3, null], ['tan', 1, 0]],
] : [
  [['fir', 2, 30], ['elm', 1, 0]],
  [['oak', 1, -2], ['elm', 2, 7]],
  [['fir', 3, null], ['oak', 2, 0], ['ash', 1, 15]],
  [['fir', 1, 5], ['elm', 1, 0], ['yew', 1, -4]],
];
const at = keys.indexOf(cursor);
const interrupted = at === (first ? 2 : 1);
const busy = interrupted && (fault === 'persistent' || (fault === 'transient' && visits < 2));
let outcome = 'ok';
if (at < 0 || process.argv.length !== 3) outcome = 'invalid';
else if (busy) outcome = 'busy';
appendFileSync(log, JSON.stringify({ cursor, outcome }) + '\n');
if (outcome === 'ok') {
  const cycleTarget = first ? keys[1] : keys[0];
  const next = fault === 'cycle' && at === 2 ? cycleTarget : keys[at + 1] ?? null;
  process.stdout.write(JSON.stringify({ rows: rows[at], next }) + '\n');
} else {
  process.stderr.write(JSON.stringify({ error: outcome }) + '\n');
  process.exitCode = outcome === 'busy' ? 75 : 2;
}
