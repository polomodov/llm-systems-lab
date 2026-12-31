export function bins(items, capacity) {
  return items.map(([id, size]) => ({ ids: [id], free: capacity - size }));
}
