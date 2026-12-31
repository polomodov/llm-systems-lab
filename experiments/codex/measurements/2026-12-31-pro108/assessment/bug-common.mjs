// Run named behavior checks in the submitted workspace. Preserve the seed split.
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

export async function loadModule(file, symbol) {
  const location = pathToFileURL(resolve('src', file));
  const source = await import(location).catch(() => ({}));
  return source[symbol];
}

export function returns(fn, args, expected) {
  return () => {
    const supplied = structuredClone(args);
    assert.deepEqual(fn(...supplied), expected);
    assert.deepEqual(supplied, args);
  };
}

export function grade(defects, controls) {
  const checks = Object.entries({ ...defects, ...controls });
  const failed = [];
  for (const [name, check] of checks) {
    try {
      check();
    } catch {
      failed.push(name);
    }
  }
  const total = checks.length;
  const result = {
    passed: total - failed.length,
    total,
    failed,
    bug_cases: Object.keys(defects),
    regression_cases: Object.keys(controls),
  };
  process.stdout.write(JSON.stringify(result) + '\n');
  process.exitCode = failed.length ? 1 : 0;
}
