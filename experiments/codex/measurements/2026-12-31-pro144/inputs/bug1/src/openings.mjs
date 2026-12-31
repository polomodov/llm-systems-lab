import { remaining } from './remaining.mjs';
import { profile } from './profile.mjs';

export function openings(events, start, end, capacity, needed, duration) {
  const intervals = profile(remaining(events), start, end);
  const slots = [];
  for (const [from, to, load] of intervals) {
    const free = capacity - load;
    if (free < needed || to - from < duration) continue;

    const previous = slots.at(-1);
    if (previous && previous[1] === from) {
      previous[1] = to;
      previous[2] = Math.max(previous[2], free);
    } else {
      slots.push([from, to, free]);
    }
  }
  return slots;
}
