// Review answers are JSON data. Only the static, verified candidates run.
import { readFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import { candidates } from './review-candidates.mjs';

const load = name => JSON.parse(readFileSync(new URL(name, import.meta.url)));
const patches = load('../inputs/reviews.json');
const key = load('./review-key.json');
const integer = (x, low, high) => Number.isInteger(x) && x >= low && x <= high;
const pair = x => Array.isArray(x) && x.length === 2;

function intervals(a) {
  if (!a.every(p => pair(p) && integer(p[0], 0, 99) && integer(p[1], p[0], 99))) return;
  const result = [];
  for (const [s, e] of a.toSorted((x, y) => x[0] - y[0])) {
    const prev = result.at(-1);
    if (prev && s <= prev[1]) prev[1] = Math.max(e, prev[1]);
    else result.push([s, e]);
  }
  return result;
}

function windowIndex(a) {
  if (a.length < 3 || a.length > 20 || !a.every(x => integer(x, -50, 50))) return;
  const sums = a.slice(2).map((x, i) => x + a[i] + a[i + 1]);
  return sums.indexOf(Math.max(...sums));
}

function records(a) {
  const valid = p => pair(p) && typeof p[0] === 'string' &&
    /^\d{1,6}$/.test(p[0]) && integer(p[1], 0, 100);
  if (a.length <= 20 && a.every(valid)) return [...new Map(a)];
}

function rooms(a) {
  const valid = p => pair(p) && integer(p[0], 0, 99) && integer(p[1], p[0] + 1, 100);
  if (a.length > 20 || !a.every(valid)) return;
  return Math.max(0, ...a.map(([t]) => a.filter(([s, e]) => s <= t && t < e).length));
}

function median(a) {
  if (!a.length || a.length > 99 || !a.every(x => integer(x, -1e10, 1e10))) return;
  const b = a.toSorted((x, y) => x - y);
  return (b[Math.floor((b.length - 1) / 2)] + b[Math.floor(b.length / 2)]) / 2;
}

const oracles = new Map([
  ['01', intervals], ['03', windowIndex], ['05', records], ['08', rooms], ['10', median],
]);

function counterexample(id, a) {
  if (!Array.isArray(a) || a.length > 200) return false;
  const expected = oracles.get(id)(a);
  if (expected === undefined) return false;
  const actual = candidates.get(id)(a);
  return !isDeepStrictEqual(actual, expected);
}

for (const [id, example] of Object.entries(key)) {
  if (example === null) continue;
  const patch = patches.find(item => item.id === id);
  if (candidates.get(id).toString() !== patch.after) throw new Error('Candidate mismatch');
  if (!counterexample(id, example)) throw new Error('Bad control');
}

const id = process.argv[2];
if (!Object.hasOwn(key, id)) throw new Error('Unknown review');
const { defect: decision, example } = JSON.parse(readFileSync(0, 'utf8'));
if (typeof decision !== 'boolean') throw new TypeError('Expected a boolean decision');
const defect = key[id] !== null;
const correct = decision === defect;
const demonstrated = defect ? counterexample(id, example) : null;
const verdict = correct && (!defect || demonstrated) ? 'pass' : 'fail';
process.stdout.write(JSON.stringify({ defect, decision, correct, demonstrated, verdict }));
