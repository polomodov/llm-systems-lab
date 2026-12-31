// Use a fresh process for the reference and each one-change variant.
// The caller supplies the read-only, network-denied OS sandbox.
import * as strict from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { lstatSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import vm from 'node:vm';

const edits = new Map([
  ['test1', [
    ['unsafe-input', 'Number.isSafeInteger(x)', 'Number.isInteger(x)'],
    ['zero-payment', 'if (!valid(cents)', 'if (!cents || !valid(cents)'],
    ['no-recipients', "throw new RangeError('No recipient');", 'return weights.slice();'],
    ['rounded-product', 'BigInt(cents) * BigInt(weight)', 'BigInt(cents * weight)'],
    ['rounded-sum', 'sum + BigInt(weight)', 'BigInt(Number(sum) + weight)'],
    ['nearest-share', 'Number(n / total)', 'Math.round(Number(n) / Number(total))'],
    ['rank-by-weight', 'n % total', 'BigInt(weights[i])'],
    ['last-wins-ties', 'a.i - b.i', 'b.i - a.i'],
    ['one-extra-cent', 'j < left', 'j < Math.min(1, left)'],
    ['reuse-input', 'return shares;', 'return Object.assign(weights, shares);'],
  ]],
  ['test2', [
    ['inclusive-expiry', 'row.expires <= time', 'row.expires < time'],
    ['skip-drop-purge', 'row.expires <= time', "action !== 'drop' && row.expires <= time"],
    ['fifo-on-read', 'cache.delete(key);', "if (action !== 'get') cache.delete(key);"],
    ['stale-overwrite-position', 'cache.delete(key);', "if (action !== 'put' || ttl === 0) cache.delete(key);"],
    ['zero-is-miss', 'previous?.value ?? null', 'previous?.value || null'],
    ['zero-ttl-insert', 'ttl > 0', 'ttl >= 0'],
    ['retain-old-expiry', 'expires: time + ttl', 'expires: previous?.expires ?? time + ttl'],
    ['minimum-one-slot', 'cache.size > capacity', 'cache.size > Math.max(1, capacity)'],
    ['read-extends-life', 'cache.set(key, previous)', 'cache.set(key, { ...previous, expires: previous.expires + 1 })'],
    ['sorted-keys', '[...cache.keys()]', '[...cache.keys()].sort()'],
  ]],
  ['test3', [
    ['empty-record', 'const fields = [];', 'if (!text) return []; const fields = [];'],
    ['omit-final-empty', '  fields.push(field);\n  return fields;', '  if (field || !fields.length) fields.push(field);\n  return fields;'],
    ['escaped-delimiter', 'simple.has(code)', "code !== '|' && simple.has(code)"],
    ['literal-tab-letter', "['t', '\\t']", "['t', 't']"],
    ['overread-hex', 'i += 3;', 'i += 4;'],
    ['reject-uppercase-hex', '0-9a-fA-F', '0-9a-f'],
    ['partial-hex', '/^[0-9a-fA-F]{2}$/', '/^[0-9a-fA-F]/'],
    ['allow-raw-cr', " || c === '\\r'", ''],
    ['scalar-offset', 'invalid(i);', 'invalid([...text.slice(0, i)].length);'],
    ['allow-dangling-escape', 'const code = text[i + 1];', "const code = text[i + 1] ?? '\\\\';"],
  ]],
]);

// Use the child process realm for both modules and structuredClone so that
// native error classes and cloned arrays work with Node's strict comparisons.
async function evaluate() {
  const { subject, tests } = JSON.parse(readFileSync(0, 'utf8'));
  const library = new vm.SyntheticModule(Object.keys(strict), function expose() {
    for (const key of Object.keys(strict)) this.setExport(key, strict[key]);
  });
  const modules = new Map([
    ['node:assert/strict', library],
    ['./subject.mjs', new vm.SourceTextModule(subject)],
  ]);
  const suite = new vm.SourceTextModule(tests);
  const imported = new Set();
  await suite.link(name => {
    imported.add(name);
    return modules.get(name);
  });
  if (imported.size !== modules.size) throw new Error('Required imports missing');
  try {
    await suite.evaluate();
  } catch {
    process.exitCode = 42;
  }
}

function run(subject, tests) {
  const child = spawnSync(process.execPath,
    ['--permission', '--experimental-vm-modules', '--max-old-space-size=64', process.argv[1], '--suite'],
    { input: JSON.stringify({ subject, tests }), env: {}, timeout: 1500,
      killSignal: 'SIGKILL', stdio: ['pipe', 'ignore', 'ignore'] });
  // Only an exception during evaluation counts as a detection.
  return child.status;
}

function grade(slug, workspace) {
  const mutations = edits.get(slug);
  if (!mutations) throw new Error('Unknown exercise');
  const total = mutations.length;
  const path = join(workspace, 'test.mjs');
  const stat = lstatSync(path);
  if (!stat.isFile() || stat.size > 128 * 1024) throw new Error('Invalid test file');
  const tests = readFileSync(path, 'utf8');
  const source = readFileSync(new URL('../inputs/' + slug + '/subject.mjs', import.meta.url), 'utf8');
  const referencePassed = run(source, tests) === 0;
  const failed = [];
  for (const [name, target, replacement] of mutations) {
    const mutant = source.replaceAll(target, replacement);
    if (source === mutant) throw new Error('Mutation no longer applies');
    if (!referencePassed || run(mutant, tests) !== 42) failed.push(name);
  }
  return { passed: total - failed.length, total, failed, reference_passed: referencePassed };
}

if (process.argv[2] === '--suite') {
  await evaluate();
} else {
  const slug = process.argv[2];
  let verdict;
  try {
    verdict = grade(slug, process.argv[3]);
  } catch {
    const names = (edits.get(slug) ?? []).map(([name]) => name);
    verdict = { passed: 0, total: names.length, failed: names, reference_passed: false };
  }
  console.log(JSON.stringify(verdict));
  process.exitCode = verdict.reference_passed && verdict.passed === verdict.total ? 0 : 1;
}
