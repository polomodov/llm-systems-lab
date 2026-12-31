export function latest(events) {
  return [...new Map(events.map(event => [event.id, event])).values()];
}
