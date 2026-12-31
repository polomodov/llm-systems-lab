import { parse } from './01-parse.mjs';
import { latest } from './02-latest.mjs';
import { canonical } from './03-aliases.mjs';
import { merge } from './04-merge.mjs';
import { subtract } from './05-subtract.mjs';
import { days } from './06-days.mjs';
import { bill } from './07-bill.mjs';

export function report(rows, aliases, tariff) {
  const events = canonical(latest(rows.map(parse)), aliases);
  const lines = bill(days(subtract(merge(events))), tariff);
  return lines.map(row => Object.values(row).join(',')).join('\n');
}
