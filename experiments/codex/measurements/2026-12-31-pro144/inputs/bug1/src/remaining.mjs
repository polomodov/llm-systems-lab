function release(parts, start, end) {
  const i = parts.findIndex(([, left, right]) => left < end && start < right);
  if (i < 0) return parts;
  const [id, left, right, units] = parts[i];
  const keep = [];
  if (left < start) keep.push([id, left, start, units]);
  if (end < right) keep.push([id, end, right, units]);
  return parts.toSpliced(i, 1, ...keep);
}

function byBooking(a, b) {
  if (a[0] === b[0]) return a[1] - b[1];
  return a[0] < b[0] ? -1 : 1;
}

export function remaining(events) {
  const active = new Map();
  for (const [kind, id, start, end, units] of events) {
    if (kind === 'book') {
      active.set(id, [[id, start, end, units]]);
    } else if (active.has(id)) {
      active.set(id, release(active.get(id), start, end));
    }
  }
  return Array.from(active.values()).flat().sort(byBooking);
}
