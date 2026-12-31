function boundaries(fragments, start, end) {
  const changes = new Map([[start, 0], [end, 0]]);
  for (const [, left, right, units] of fragments) {
    const from = Math.max(start, left);
    const to = Math.min(end, right);
    if (from >= to) continue;
    changes.set(from, units);
    changes.set(to, -units);
  }
  return Array.from(changes).sort(([a], [b]) => a - b);
}

export function profile(fragments, start, end) {
  const points = boundaries(fragments, start, end);
  const result = [];
  let load = 0;
  for (let i = 0; i + 1 < points.length; i++) {
    const [from, delta] = points[i];
    const to = points[i + 1][0];
    load += delta;
    result.push([from, to, load]);
  }
  return result;
}
