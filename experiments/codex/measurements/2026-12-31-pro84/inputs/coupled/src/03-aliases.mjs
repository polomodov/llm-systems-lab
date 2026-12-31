export function canonical(events, aliases) {
  const names = new Map(aliases);
  return events.map(row => ({ ...row, station: names.get(row.station) ?? row.station }));
}
