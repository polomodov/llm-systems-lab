const DAY = 1440;

export function toUtc(day, minute, east) {
  const shifted = minute - east;
  const clock = (shifted + DAY) % DAY;
  return [day, clock];
}
