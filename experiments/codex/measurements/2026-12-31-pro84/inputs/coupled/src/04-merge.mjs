export function merge(events) {
  return events.map(({ station, kind, start, end }) => ({ station, kind, start, end }));
}
