const DAY = 1440;

export function toLocal(day, minute, east) {
  const shifted = minute + east;
  return [day, (shifted + DAY) % DAY];
}
