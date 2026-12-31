import { toUtc } from './depart.mjs';
import { toLocal } from './arrive.mjs';

export function itinerary(start, legs) {
  const [day, minute] = toUtc(...start);
  let absolute = day * 1440 + minute;
  return legs.map(([elapsed, east]) => {
    absolute += elapsed;
    const utcDay = Math.floor(absolute / 1440);
    return toLocal(utcDay, absolute - utcDay * 1440, east);
  });
}
