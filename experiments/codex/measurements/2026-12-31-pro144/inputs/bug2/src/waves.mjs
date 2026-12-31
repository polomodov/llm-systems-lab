function distances(index, changed, barriers) {
  const links = new Map(index);
  const blocked = new Set(barriers);
  const seen = new Map();
  const stack = changed.map(name => [name, 0]);

  while (stack.length) {
    const [name, distance] = stack.pop();
    if (seen.has(name) || blocked.has(name)) continue;
    seen.set(name, distance);
    for (const consumer of links.get(name)) {
      stack.push([consumer, distance + 1]);
    }
  }
  return seen;
}

export function waves(index, changed, barriers) {
  const levels = distances(index, changed, barriers);
  const result = [];
  for (const [name] of index) {
    if (!levels.has(name)) continue;
    const depth = levels.get(name);
    result[depth] ??= [];
    result[depth].push(name);
  }
  return result;
}
