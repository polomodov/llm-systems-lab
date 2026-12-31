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

// Small bounded examples allow exhaustive ordering and direct interval checks.
function best(jobs, outages) {
  let result = { reward: 0, finish: 0, slots: [] };
  function better(a, b) {
    if (a.reward !== b.reward) return a.reward > b.reward;
    if (a.slots.length !== b.slots.length) return a.slots.length > b.slots.length;
    if (a.finish !== b.finish) return a.finish < b.finish;
    const i = a.slots.findIndex((slot, k) => slot.id !== b.slots[k].id);
    return i !== -1 && a.slots[i].id < b.slots[i].id;
  }
  function visit(slots, reward, finish, remaining) {
    const candidate = { slots, reward, finish };
    if (better(candidate, result)) result = candidate;
    for (const job of remaining) {
      if (!job.needs.every(id => slots.some(s => s.id === id))) continue;
      let start = Math.max(job.ready, finish);
      while (start + job.length <= job.due &&
             outages.some(([s, e]) => start < e && start + job.length > s)) start++;
      const end = start + job.length;
      if (end > job.due) continue;
      visit([...slots, { id: job.id, start, end }], reward + job.reward, end,
        remaining.filter(j => j !== job));
    }
  }
  visit([], 0, 0, jobs);
  return result;
}

const { plan } = await import(pathToFileURL(join(process.argv[2], 'src/plan.mjs'))).catch(() => ({}));
const job = (id, ready, length, due, reward, needs = []) => ({ id, ready, length, due, reward, needs });
function scenario(name, jobs, outages = []) {
  test(name, () => {
    const input = structuredClone([jobs, outages]);
    assert.deepEqual(plan(...input), best(jobs, outages));
    assert.deepEqual(input, [jobs, outages]);
  });
}

scenario('empty', []);
scenario('no-fit', [job('x', 2, 6, 7, 11), job('y', 1, 4, 7, 9)], [[4, 6]]);
scenario('ends-at-outage', [job('b', 0, 2, 6, 3), job('a', 0, 2, 2, 5)], [[2, 4]]);
scenario('nested-touching-outages', [job('J', 1, 3, 16, 8)],
  [[9, 12], [4, 7], [5, 6], [12, 13], [3, 9]]);
scenario('late-start', [job('a', 0, 5, 10, 6), job('b', 2, 2, 4, 4)]);
scenario('reject-greedy', [job('a', 0, 4, 4, 7), job('b', 0, 2, 3, 4), job('c', 1, 2, 4, 4)]);
scenario('more-jobs-before-finish', [job('a', 0, 1, 1, 8), job('b', 0, 1, 1, 8),
  job('c', 5, 1, 6, 0, ['b'])]);
scenario('finish-before-id', [job('a', 3, 1, 9, 2), job('b', 0, 3, 9, 2)]);
scenario('equal-finish-after-gate', [job('b', 0, 3, 7, 2), job('a', 2, 1, 7, 2),
  job('gate', 8, 1, 9, 1, ['a', 'b'])]);
scenario('ascii-order', ['a1', 'a10', 'a', 'Z', 'a2'].map(id => job(id, 0, 1, 5, 1)));
scenario('cycles-and-missing', [job('x', 0, 1, 9, 7, ['y']), job('y', 0, 1, 9, 8, ['x']),
  job('z', 0, 1, 9, 3, ['x']), job('p', 0, 1, 9, 9, ['q']), job('a', 2, 1, 5, 0)]);
scenario('self-and-special-ids', [job('constructor', 0, 1, 3, 2), job('self', 0, 1, 2, 9, ['self']),
  job('__proto__', 0, 2, 4, 5, ['constructor'])]);
scenario('zero-reward-prerequisite', [job('end', 0, 1, 5, 10, ['l', 'r']), job('r', 0, 2, 5, 0),
  job('l', 1, 2, 5, 0), job('z', 0, 1, 6, 8)]);
scenario('upper-bounds', [job('s', 0, 3, 100000, 100000), job('t', 99999, 1, 100000, 100000)], [[0, 99996]]);
scenario('ten-competing', Array.from({ length: 10 }, (_, i) => job(String(i), i % 4, 1 + i % 3, 5 + i % 6,
  7 * i % 11, i > 4 ? [String(i - 5)] : [])), [[6, 7], [2, 3]]);
for (let n = 1; n <= 6; n++) {
  const jobs = Array.from({ length: 7 }, (_, i) => job(String(i), (i + n) % 5, 1 + (i * n) % 3,
    4 + (i * 2 + n) % 8, (i * 5 + n) % 9, i % 3 === 1 ? [String(i - 1)] : []));
  scenario('shift-' + n, jobs.reverse(), [[8, 9], [n, n + 1]]);
}

console.log(JSON.stringify({ passed: total - failed.length, total, failed }));
process.exitCode = failed.length ? 1 : 0;
