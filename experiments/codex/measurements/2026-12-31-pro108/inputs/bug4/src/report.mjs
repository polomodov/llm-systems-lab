import { inspect } from './inspect.mjs';
import { combine } from './combine.mjs';

export function report(batches) {
  let level = batches.map(inspect);
  while (level.length > 1) {
    const next = [];
    for (let i = 0; i < level.length; i += 2) {
      const right = level[i + 1];
      next.push(right ? combine(level[i], right) : level[i]);
    }
    level = next;
  }
  return level[0]?.peaks ?? [];
}
